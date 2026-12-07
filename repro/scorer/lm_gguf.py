"""lm-evaluation-harness model that runs a GGUF file through gguf-score.exe.

Tokenisation, empty-context handling, perplexity windowing and chat templating are the
harness's own HFLM code, borrowed method by method, with the same Hugging Face tokenizer
as the transformers runs. Only the forward pass differs: it is done by the llama.cpp
build whose speed Arm B reports.

Run like the lm_eval command line:
    python scorer/lm_gguf.py --model gguf-score --model_args \
        gguf=models/x.gguf,tokenizer=Qwen/Qwen2.5-1.5B-Instruct,threads=8 --tasks arc_easy
"""
import os
import subprocess
import sys

from lm_eval.api.model import TemplateLM
from lm_eval.api.registry import register_model
from lm_eval.models.huggingface import HFLM
from lm_eval.models.utils import handle_stop_sequences, has_bos_prefix, postprocess_generated_text
from tqdm import tqdm
from transformers import AutoTokenizer

EXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gguf-score.exe")


@register_model("gguf-score")
class GGUFScoreLM(TemplateLM):
    tok_encode = HFLM.tok_encode
    tok_decode = HFLM.tok_decode
    prefix_token_id = HFLM.prefix_token_id
    eot_token_id = HFLM.eot_token_id
    tokenizer_name = HFLM.tokenizer_name
    apply_chat_template = HFLM.apply_chat_template
    loglikelihood_rolling = HFLM.loglikelihood_rolling

    def __init__(self, gguf, tokenizer, threads=8, max_length=4096, batch_size=1, **kwargs):
        super().__init__()
        self.tokenizer = AutoTokenizer.from_pretrained(tokenizer)
        self.backend = "causal"
        self.add_bos_token = None
        self.custom_prefix_token_id = None
        self.chat_template_args = {}
        self.think_end_token = None
        self.batch_size = 1  # used only by the rolling-window loop
        self._max_length = int(max_length)
        self.gguf = gguf
        self.proc = subprocess.Popen(
            [EXE, gguf, str(int(threads))], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            text=True, bufsize=1 << 20,
        )
        hello = self._read().split()
        assert hello[0] == "ready", hello
        assert int(hello[1]) >= len(self.tokenizer), "tokenizer has more ids than the model"

    @property
    def max_length(self):
        return self._max_length

    @property
    def max_gen_toks(self):
        return 256

    @property
    def device(self):
        return "cpu"

    def get_model_info(self):
        return {"model_name": os.path.basename(self.gguf)}

    def _send(self, text):
        self.proc.stdin.write(text + "\n")
        self.proc.stdin.flush()

    def _read(self):
        line = self.proc.stdout.readline()
        if not line:
            raise RuntimeError(f"gguf-score stopped (exit code {self.proc.poll()})")
        return line.strip()

    @staticmethod
    def _fmt(tokens):
        return " ".join(map(str, [len(tokens), *tokens]))

    def _loglikelihood_tokens(self, requests, disable_tqdm=False, override_bs=None):
        # same truncation as HFLM: drop the final token from the input, keep max_length
        prepared = []
        for idx, (key, context_enc, cont) in enumerate(requests):
            full = (list(context_enc) + list(cont))[-(self.max_length + 1):]
            assert cont and len(cont) < len(full), "continuation fills the whole window"
            prepared.append((tuple(full[: -len(cont)]), list(cont), idx, key))
        groups = {}
        for item in prepared:
            groups.setdefault(item[0], []).append(item)
        results = [None] * len(requests)
        quiet = disable_tqdm or len(requests) < 2
        with tqdm(total=len(requests), desc="Scoring", disable=quiet, mininterval=60) as bar:
            for context in sorted(groups):  # neighbours share prefixes, which are re-used
                items = groups[context]
                self._send(" ".join(["L", self._fmt(context), str(len(items)),
                                     *(self._fmt(i[1]) for i in items)]))
                for _, _, idx, key in items:
                    logp, greedy = self._read().split()
                    results[idx] = (float(logp), bool(int(greedy)))
                    if key is not None:
                        self.cache_hook.add_partial("loglikelihood", key, results[idx])
                bar.update(len(items))
        return results

    def generate_until(self, requests, disable_tqdm=False):
        eos = self.tok_decode(self.eot_token_id, skip_special_tokens=False)
        out = []
        for req in tqdm(requests, desc="Generating", disable=disable_tqdm, mininterval=60):
            context, gen_kwargs = req.args
            kwargs = dict(gen_kwargs)
            until = handle_stop_sequences(kwargs.get("until"), eos=eos)
            max_new = int(kwargs.get("max_gen_toks", self.max_gen_toks))
            special = {}
            if has_bos_prefix(context, getattr(self.tokenizer, "bos_token", None)):
                special = {"add_special_tokens": False}
            enc = self.tokenizer.encode(context, **special)[-(self.max_length - max_new):]
            self._send("G " + self._fmt(enc))
            tokens = []
            while True:
                tokens.append(int(self._read()))
                text = self.tok_decode(tokens)
                if (len(tokens) >= max_new or tokens[-1] == self.eot_token_id
                        or any(stop and stop in text for stop in until)):
                    break
                self._send("N")
            text = postprocess_generated_text(self.tok_decode(tokens), until, think_end_token=None)
            out.append(text)
            self.cache_hook.add_partial("generate_until", (context, gen_kwargs), text)
        return out


if __name__ == "__main__":
    from lm_eval.__main__ import cli_evaluate

    sys.exit(cli_evaluate())
