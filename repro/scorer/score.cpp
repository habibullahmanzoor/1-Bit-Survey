// Token-level log-likelihood and greedy-generation server over stdin/stdout, linked
// against the same static llama.cpp build as the llama-bench binary timed in Arm B, so
// that accuracy is measured on the GGUF files and kernels whose speed is reported.
// Tokenisation is done by the caller (lm_gguf.py): only token ids cross the pipe.
//
//   usage: gguf-score model.gguf n_threads
//   L <nctx> ctx... <ncont> (<len> tok...)*ncont   -> ncont lines "<logprob> <is_greedy>"
//   G <nctx> ctx...                                 -> "<token>" ; then repeatedly
//   N                                               -> next greedy token
//   Q                                               -> quit
#include "llama.h"

#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

static const int N_CTX = 8192;
static const int N_BATCH = 2048;
static const int N_PAR = 12;  // continuations scored side by side (sequence ids 1..N_PAR)
static const int FLUSH = 512; // scored positions per decode call (bounds the logits buffer)

static llama_context * ctx;
static llama_memory_t mem;
static int n_vocab;
static std::vector<llama_token> cached;  // tokens currently held in sequence 0

static void die(const char * msg) {
    fprintf(stderr, "gguf-score: %s\n", msg);
    exit(1);
}

static void add(llama_batch & b, llama_token tok, int pos, int seq, bool logits) {
    int i = b.n_tokens++;
    b.token[i] = tok;
    b.pos[i] = pos;
    b.n_seq_id[i] = 1;
    b.seq_id[i][0] = seq;
    b.logits[i] = logits;
}

// log-probability of `target` and whether it is the arg max
static void score_row(const float * row, llama_token target, double & logp, bool & greedy) {
    float best = row[0];
    int arg = 0;
    for (int v = 1; v < n_vocab; v++) {
        if (row[v] > best) { best = row[v]; arg = v; }
    }
    double sum = 0;
    for (int v = 0; v < n_vocab; v++) sum += std::exp((double) row[v] - best);
    logp += (double) row[target] - best - std::log(sum);
    greedy = greedy && arg == target;
}

// Leave sequence 0 holding exactly `toks`, re-using the longest common prefix, and
// return the logits that follow the last token.
static const float * prime(const std::vector<llama_token> & toks, llama_batch & b) {
    int n = (int) toks.size();
    if (n < 1 || n >= N_CTX) die("context length out of range");
    int keep = 0;
    while (keep < (int) cached.size() && keep < n - 1 && cached[keep] == toks[keep]) keep++;
    for (int s = 1; s <= N_PAR; s++) llama_memory_seq_rm(mem, s, -1, -1);
    if (keep == 0 || !llama_memory_seq_rm(mem, 0, keep, -1)) {
        llama_memory_clear(mem, true);
        keep = 0;
    }
    for (int start = keep; start < n; start += N_BATCH) {
        b.n_tokens = 0;
        int end = std::min(n, start + N_BATCH);
        for (int p = start; p < end; p++) add(b, toks[p], p, 0, p == n - 1);
        if (llama_decode(ctx, b) != 0) die("decode failed (context)");
    }
    cached = toks;
    return llama_get_logits_ith(ctx, b.n_tokens - 1);
}

static void loglik(const std::vector<llama_token> & context,
                   const std::vector<std::vector<llama_token>> & conts, llama_batch & b) {
    const int nc = (int) conts.size();
    const int n = (int) context.size();
    std::vector<double> logp(nc, 0.0);
    std::vector<char> greedy(nc, 1);

    const float * first = prime(context, b);
    for (int i = 0; i < nc; i++) {  // the first token of every continuation
        bool g = true;
        score_row(first, conts[i][0], logp[i], g);
        greedy[i] = g;
    }

    int next = 0;
    while (next < nc) {
        // take up to N_PAR continuations whose cells fit beside the context
        std::vector<int> group;
        int cells = n;
        while (next < nc && (int) group.size() < N_PAR) {
            int extra = (int) conts[next].size() - 1;
            if (n + extra >= N_CTX) die("continuation too long");
            if (!group.empty() && cells + extra > N_CTX) break;
            cells += extra;
            group.push_back(next++);
        }
        // (index of continuation, position within it) for every batch slot
        std::vector<std::pair<int, int>> slots;
        auto flush = [&]() {
            if (b.n_tokens == 0) return;
            if (llama_decode(ctx, b) != 0) die("decode failed (continuation)");
            for (int k = 0; k < b.n_tokens; k++) {
                int i = slots[k].first, j = slots[k].second;
                bool g = greedy[i];
                score_row(llama_get_logits_ith(ctx, k), conts[i][j + 1], logp[i], g);
                greedy[i] = g;
            }
            b.n_tokens = 0;
            slots.clear();
        };
        b.n_tokens = 0;
        for (int s = 0; s < (int) group.size(); s++) {
            int i = group[s];
            if (conts[i].size() < 2) continue;
            llama_memory_seq_cp(mem, 0, s + 1, -1, -1);
            for (int j = 0; j + 1 < (int) conts[i].size(); j++) {
                add(b, conts[i][j], n + j, s + 1, true);
                slots.push_back({i, j});
                if (b.n_tokens == FLUSH) flush();
            }
        }
        flush();
        for (int s = 1; s <= N_PAR; s++) llama_memory_seq_rm(mem, s, -1, -1);
    }
    for (int i = 0; i < nc; i++) printf("%.10f %d\n", logp[i], (int) greedy[i]);
    fflush(stdout);
}

static std::vector<llama_token> read_tokens() {
    int n = 0;
    if (!(std::cin >> n) || n < 0) die("bad length");
    std::vector<llama_token> t(n);
    for (auto & x : t) {
        if (!(std::cin >> x) || x < 0 || x >= n_vocab) die("bad token id");
    }
    return t;
}

static void quiet(ggml_log_level level, const char * text, void *) {
    if (level == GGML_LOG_LEVEL_ERROR) fputs(text, stderr);
}

int main(int argc, char ** argv) {
    if (argc != 3) die("usage: gguf-score model.gguf n_threads");
    llama_log_set(quiet, nullptr);
    llama_backend_init();

    llama_model_params mp = llama_model_default_params();
    mp.n_gpu_layers = 0;
    llama_model * model = llama_model_load_from_file(argv[1], mp);
    if (!model) die("cannot load model");
    n_vocab = llama_vocab_n_tokens(llama_model_get_vocab(model));

    llama_context_params cp = llama_context_default_params();
    cp.n_ctx = N_CTX;
    cp.n_batch = N_BATCH;
    cp.n_ubatch = 512;
    cp.n_seq_max = N_PAR + 1;
    cp.kv_unified = true;
    cp.n_threads = atoi(argv[2]);
    cp.n_threads_batch = atoi(argv[2]);
    ctx = llama_init_from_model(model, cp);
    if (!ctx) die("cannot create context");
    mem = llama_get_memory(ctx);
    llama_batch b = llama_batch_init(N_BATCH, 0, 1);

    printf("ready %d\n", n_vocab);
    fflush(stdout);

    const float * gen_logits = nullptr;
    std::string cmd;
    auto emit_greedy = [&]() {
        int arg = (int) (std::max_element(gen_logits, gen_logits + n_vocab) - gen_logits);
        printf("%d\n", arg);
        fflush(stdout);
        return arg;
    };
    int last = -1;
    while (std::cin >> cmd) {
        if (cmd == "Q") break;
        if (cmd == "L") {
            std::vector<llama_token> context = read_tokens();
            int nc = 0;
            std::cin >> nc;
            std::vector<std::vector<llama_token>> conts(nc);
            for (auto & c : conts) {
                c = read_tokens();
                if (c.empty()) die("empty continuation");
            }
            loglik(context, conts, b);
        } else if (cmd == "G") {
            std::vector<llama_token> context = read_tokens();
            gen_logits = prime(context, b);
            last = emit_greedy();
        } else if (cmd == "N") {
            if (last < 0) die("N before G");
            b.n_tokens = 0;
            add(b, last, (int) cached.size(), 0, true);
            if (llama_decode(ctx, b) != 0) die("decode failed (generation)");
            cached.push_back(last);
            gen_logits = llama_get_logits_ith(ctx, 0);
            last = emit_greedy();
        } else {
            die("unknown command");
        }
    }
    llama_batch_free(b);
    llama_free(ctx);
    llama_model_free(model);
    return 0;
}
