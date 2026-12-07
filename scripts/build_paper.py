# -*- coding: utf-8 -*-
"""Assemble draft/*.md into 1bit-llm-survey.tex + generate references.bib + table .tex."""
import csv, re, os
os.chdir(r"c:\python experiments\survy papers\1 bit")
META = "scripts/pdf-metadata.tsv"  # <tab>-sep: local_file, arXiv-id-or-venue, title  (extracted once via pdftotext)

inv = {r['id']: r for r in csv.DictReader(open('data/inventory.csv', encoding='utf-8'))}
refs = {}
for line in open(META, encoding='utf-8', errors='replace'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 3:
        refs[p[0]] = (p[1].strip(), p[2].strip())

ARXIV_FIX = {
 '2024_Malinovskii_pv-tuning-beyond-ste.pdf': '2405.14852',
 '2024_Sundaram_llavaolmobitnet1b-ternary-llm-multimodal.pdf': '2408.13402',
 '2025_extra-rmsnorm-finetuning-to-1.58-bits.pdf': '2505.08823',
 '2025_Wang_bitnet-1bit-pretraining-JMLR.pdf': '',
}
TITLE_FIX = {
 '2024_Dong_stbllm-breaking-1bit-barrier-structural-binarization.pdf': 'STBLLM: Breaking the 1-Bit Barrier with Structured Binary LLMs',
 '2024_Tang_bi-mamba-1bit-state-space-models.pdf': 'Bi-Mamba: Towards Accurate 1-Bit State Space Models',
 '2025_Wang_bitnet-1bit-pretraining-JMLR.pdf': 'BitNet: 1-bit Pre-training for Large Language Models',
 '2025_addition-is-almost-all-you-need-double-binary-factorization.pdf': 'Addition is almost all you need: Compressing large language models with double binary factorization',
 '2025_bitnet-distillation.pdf': 'BitNet Distillation',
 '2025_multi-boolean-architectures-efficient-llms.pdf': 'Highly Efficient and Effective LLMs with Multi-Boolean Architectures',
 '2025_progressive-binarization-semi-structured-pruning-llm.pdf': 'Progressive Binarization with Semi-Structured Pruning for LLMs',
 '2025_tenet-sparsity-aware-lut-ternary-llm-edge.pdf': 'TENET: An Efficient Sparsity-Aware LUT-Centric Architecture for Ternary LLM Inference on Edge',
 '2026_NativeTernary-self-delimiting-binary-encoding-ternary-weights.pdf': 'NativeTernary: A Self-Delimiting Binary Encoding for Ternary Neural Network Weights',
 '2026_Litespark-simd-ternary-1.58bit-cpu.pdf': 'Litespark Inference for CPUs: Ultra-Fast SIMD Framework for Ternary (1.58-bit) Language Models',
 '2026_TOM-ternary-rom-accelerator-llm-edge.pdf': 'TOM: A Ternary Read-only Memory Accelerator for LLM-powered Edge Intelligence',
 '2026_hgf-hybrid-gated-flow-stabilizing-1.58bit-llms.pdf': 'Hybrid Gated Flow (HGF): Stabilizing 1.58-bit LLMs via Selective Low-Rank Correction',
 '2024_resilient-efficient-llms-efficiency-robustness.pdf': 'Towards Resilient and Efficient LLMs: A Comparative Study of Efficiency, Performance, and Adversarial Robustness',
 '2024_BEExformer-binarized-transformer-early-exits.pdf': 'BEExformer: A Fast Inferencing Binarized Transformer with Early Exits',
 '2022_Qin_bibert.pdf': 'BiBERT: Accurate Fully Binarized BERT',
 '2023_Yuan_pb-llm-partially-binarized.pdf': 'PB-LLM: Partially Binarized Large Language Models',
 '2024_Li_arb-llm-alternating-refined-binarization.pdf': 'ARB-LLM: Alternating Refined Binarizations for Large Language Models',
 '2025_Huang_Tequila-trapping-free-ternary-quantization.pdf': 'Tequila: Trapping-free Ternary Quantization for Large Language Models',
 '2025_PT2-LLM-post-training-ternarization.pdf': 'PT2-LLM: Post-Training Ternarization for Large Language Models',
 '2025_Tabesh_CAGE-curvature-aware-gradient-estimation.pdf': 'CAGE: Curvature-Aware Gradient Estimation for Accurate Quantization-Aware Training',
 '2026_nanoquant-sub-1bit-quantization-llms.pdf': 'NanoQuant: Efficient Sub-1-Bit Quantization of Large Language Models',
 '2025_challenging-gpu-dominance-cpu-on-device-llm.pdf': 'Challenging GPU Dominance: When CPUs Outperform for On-Device LLM Inference',
 '2026_EdgeRazor-mixed-precision-qad-lightweight-llm.pdf': 'EdgeRazor: A Lightweight Framework for LLMs via Mixed-Precision Quantization-Aware Distillation',
 '2025_iFairy-2bit-complex-llm-pm1-pmi.pdf': 'iFairy: the First 2-bit Complex LLM with All Parameters in $\\pm 1, \\pm i$',
 '2025_Fairy2i-complex-llm-from-real-llm.pdf': 'Fairy2i: Training Complex LLMs from Real LLMs',
}
VJ = {'JMLR': 'Journal of Machine Learning Research', 'Neural-Networks': 'Neural Networks',
      'TMLR': 'Transactions on Machine Learning Research',
      'IEEE-OJSSCS': 'IEEE Open Journal of the Solid-State Circuits Society',
      'IEEE-TPAMI': 'IEEE Transactions on Pattern Analysis and Machine Intelligence',
      'IEEE-RAL': 'IEEE Robotics and Automation Letters',
      'IEEE-TSUSC': 'IEEE Transactions on Sustainable Computing',
      'IEEE-TVLSI': 'IEEE Transactions on Very Large Scale Integration (VLSI) Systems',
      'TACL': 'Transactions of the Association for Computational Linguistics'}
# Matched by substring in dict order, so 'ACL-Findings' must precede 'ACL'.
VC = {'ACL-Findings': 'Findings of the Association for Computational Linguistics (ACL)',
      'NeurIPS': 'Advances in Neural Information Processing Systems (NeurIPS)',
      'ICLR': 'International Conference on Learning Representations (ICLR)',
      'ICML': 'International Conference on Machine Learning (ICML)',
      'ACL': 'Annual Meeting of the Association for Computational Linguistics (ACL)',
      'Interspeech': 'Interspeech', 'COLM': 'Conference on Language Modeling (COLM)',
      'MLSys': 'Proceedings of Machine Learning and Systems (MLSys)',
      'ACML': 'Asian Conference on Machine Learning (ACML)',
      'EuroSys': 'European Conference on Computer Systems (EuroSys)',
      'DATE': 'Design, Automation and Test in Europe (DATE)',
      'ASP-DAC': 'Asia and South Pacific Design Automation Conference (ASP-DAC)',
      'CVPRW': 'IEEE/CVF CVPR Workshops', 'MobiSys': 'ACM MobiSys',
      'ECAI': 'European Conference on Artificial Intelligence (ECAI)',
      'ECCV': 'European Conference on Computer Vision (ECCV)',
      'ICCAD': 'IEEE/ACM International Conference on Computer-Aided Design (ICCAD)',
      'AAAI': 'AAAI Conference on Artificial Intelligence',
      'ISPASS': 'IEEE International Symposium on Performance Analysis of Systems and Software (ISPASS)',
      'DeLTA': 'Deep Learning Theory and Applications (DeLTA)',
      'BabyLM': 'Proceedings of the First BabyLM Workshop',
      'AICCC': 'Artificial Intelligence and Cloud Computing Conference (AICCC)',
      'FET': 'International Conference on Frontiers of Engineering and Emerging Technologies (FET)'}

# Full author lists confirmed against the venue's own record, keyed by inventory id.
AUTHOR_FIX = {
 'Zhu2025-Squeeze10': 'Qingcheng Zhu and Yangyang Ren and Linlin Yang and Yanjing Li and Sheng Xu and Haodong Zhu and Juan Zhang and Runqi Wang and Baochang Zhang',
 'Bhatnagar2025-LUQ': 'Shubhang Bhatnagar and Andy Xu and Kar-Han Tan and Narendra Ahuja',
 'Abdelmaksoud2025-ADiP': 'Ahmed J. Abdelmaksoud and Cristian Sestito and Shiwei Wang and Themis Prodromakis',
 'Abdelmaksoud2026-DLegion': 'Ahmed J. Abdelmaksoud and Cristian Sestito and Shiwei Wang and Themis Prodromakis',
 'Parvathy2026-SPARQLe': 'Aradhana Mohan Parvathy and Soumendu Kumar Ghosh and Shamik Kundu and Arnab Raha and Souvik Kundu and Deepak A. Mathaikutty and Anand Raghunathan',
 'Shi2026-OpenPangu': 'Tong Shi and Jiacheng Wang and Hui Xie and Ying Li and Aishan Liu and Jinyang Guo and Xianglong Liu',
 'Abreu2025-Loihi2': 'Steven Abreu and Sumit Bam Shrestha and Rui-Jie Zhu and Jason Eshraghian',
 'Shinde2026-DFSSM': 'Chirag Shinde',
 'Shiratsuchi2025-ReservoirMMF': 'Takumi Shiratsuchi and Yuichiro Tanaka and Hakaru Tamukoh',
 'Wang2026-MemeBQ': 'Yuanhui Wang and Kunlong Liu and Minnan Pei and Zhangming Li and Peisong Wang and Qinghao Hu',
 'MiniCPM2025-MiniCPM4': '{MiniCPM Team}',
 'Bengio2013-STE': 'Yoshua Bengio and Nicholas Léonard and Aaron Courville',
 'Courbariaux2015-BinaryConnect': 'Matthieu Courbariaux and Yoshua Bengio and Jean-Pierre David',
 'Rastegari2016-XNORNet': 'Mohammad Rastegari and Vicente Ordonez and Joseph Redmon and Ali Farhadi',
 'Bai2021-BinaryBERT': 'Haoli Bai and Wei Zhang and Lu Hou and Lifeng Shang and Jing Jin and '
                        'Xin Jiang and Qun Liu and Michael Lyu and Irwin King',
 'Qin2022-BiBERT': 'Haotong Qin and Yifu Ding and Mingyuan Zhang and Qinghua Yan and '
                    'Aishan Liu and Qingqing Dang and Ziwei Liu and Xianglong Liu',
 'Kim2023-TSLD': 'Minsoo Kim and Sihwa Lee and Janghwan Lee and Sukjin Hong and '
                  'Du-Seong Chang and Wonyong Sung and Jungwook Choi',
 'Wang2023-BitNet': 'Hongyu Wang and Shuming Ma and Li Dong and Shaohan Huang and '
                     'Huaijie Wang and Lingxiao Ma and Fan Yang and Ruiping Wang and Yi Wu and Furu Wei',
 'Shang2023-PBLLM': 'Yuzhang Shang and Zhihang Yuan and Qiang Wu and Zhen Dong',
 'Ansar2024-BEExformer': 'Wazib Ansar and Saptarsi Goswami and Amlan Chakrabarti',
 'Chen2024-DBLLM': 'Hong Chen and Chengtao Lv and Liang Ding and Haotong Qin and Xiabin Zhou and '
                    'Yifu Ding and Xuebo Liu and Min Zhang and Jinyang Guo and Xianglong Liu and Dacheng Tao',
 'Chen2024-EfficientQAT': 'Mengzhao Chen and Wenqi Shao and Peng Xu and Jiahao Wang and '
                           'Peng Gao and Kaipeng Zhang and Ping Luo',
 'Daliri2024-Theory1bit': 'Majid Daliri and Zhao Song and Chiwun Yang',
 'Dong2024-STBLLM': 'Peijie Dong and Lujun Li and Yuedong Zhong and Dayou Du and Ruibo Fan and '
                     'Yuhan Chen and Zhenheng Tang and Qiang Wang and Wei Xue and Yike Guo and Xiaowen Chu',
 'Du2024-BitDistiller': 'Dayou Du and Yijia Zhang and Shijie Cao and Jiaqi Guo and '
                         'Ting Cao and Xiaowen Chu and Ningyi Xu',
 'Das2024-GenBFA': 'Sanjay Das and Swastik Bhattacharya and Souvik Kundu and Shamik Kundu and '
                    'Anand Menon and Arnab Raha and Kanad Basu',
 'Gong2024-SurveyLowbit': 'Ruihao Gong and Yifu Ding and Zining Wang and Chengtao Lv and Xingyu Zheng and '
                           'Jinyang Du and Jinyang Guo and Xianglong Liu and Haotong Qin and Michele Magno and '
                           'Yang Yong and Shiqiao Gu and Dahua Lin',
 'Huang2024-BiLLM': 'Wei Huang and Yangdong Liu and Haotong Qin and Ying Li and Shiming Zhang and '
                     'Xianglong Liu and Michele Magno and Xiaojuan Qi',
 'Jo2024-BinaryMoS': 'Dongwon Jo and Taesu Kim and Yulhwa Kim and Jae-Joon Kim',
 'Kaushal2024-Spectra': 'Ayush Kaushal and Tejas Vaidhya and Arnab Kumar Mondal and '
                         'Tejas Pandey and Aaryan Bhagat and Irina Rish',
 'Zhao2024-DQT': 'Kaiyan Zhao and Tsuguchika Tabaru and Kenichi Kobayashi and Takumi Honda and '
                  'Masafumi Yamazaki and Yoshimasa Tsuruoka',
 'Kumar2024-ScalingLawsPrecision': 'Tanishq Kumar and Zachary Ankner and Benjamin F. Spector and '
                                    'Blake Bordelon and Niklas Muennighoff and Mansheej Paul and '
                                    'Cengiz Pehlevan and Christopher Ré and Aditi Raghunathan',
 'Li2024-ARBLLM': 'Zhiteng Li and Xianglong Yan and Tianao Zhang and Haotong Qin and Dong Xie and '
                   'Jiang Tian and Zhongchao Shi and Linghe Kong and Yulun Zhang and Xiaokang Yang',
 'Ma2024-BitNetB158': 'Shuming Ma and Hongyu Wang and Lingxiao Ma and Lei Wang and Wenhui Wang and '
                       'Shaohan Huang and Li Dong and Ruiping Wang and Jilong Xue and Furu Wei',
 'Ma2024-FBILLM': 'Liqun Ma and Mingjie Sun and Zhiqiang Shen',
 'Malekar2024-MatmulOrNot': 'Jinendra Malekar and Mohammed E. Elbtity and Ramtin Zand',
 'Malinovskii2024-PVTuning': 'Vladimir Malinovskii and Denis Mazur and Ivan Ilin and Denis Kuznedelev and '
                              'Konstantin Burlachenko and Kai Yi and Dan Alistarh and Peter Richtarik',
 'Nielsen2024-Reloaded': 'Jacob Nielsen and Peter Schneider-Kamp',
 'Nielsen2024-WhenEnough': 'Jacob Nielsen and Lukas Galke and Peter Schneider-Kamp',
 'Ouyang2024-QiDScaling': 'Xu Ouyang and Tao Ge and Thomas Hartvigsen and Zhisong Zhang and '
                           'Haitao Mi and Dong Yu',
 'Sundaram2024-LLaVaOLMoBitnet': 'Jainaveen Sundaram and Ravi Iyer',
 'Tang2024-BiMamba': 'Shengkun Tang and Liqun Ma and Haonan Li and Mingjie Sun and Zhiqiang Shen',
 'Wang2024-1bitAIInfra': 'Jinheng Wang and Hansong Zhou and Ting Song and Shaoguang Mao and '
                          'Shuming Ma and Hongyu Wang and Yan Xia and Furu Wei',
 'Wang2024-BitNetA48': 'Hongyu Wang and Shuming Ma and Furu Wei',
 'Wang2024-QSparse': 'Hongyu Wang and Shuming Ma and Ruiping Wang and Furu Wei',
 'Xu2024-OneBit': 'Yuzhuang Xu and Xu Han and Zonghan Yang and Shuo Wang and Qingfu Zhu and '
                   'Zhiyuan Liu and Weidong Liu and Wanxiang Che',
 'Zhu2024-MatmulFree': 'Rui-Jie Zhu and Yu Zhang and Steven Abreu and Ethan Sifferman and Tyler Sheaves and '
                        'Yiqiao Wang and Dustin Richmond and Sumit Bam Shrestha and Peng Zhou and Jason K. Eshraghian',
 'Dehghankar2024-EfficientMatmul': 'Mohsen Dehghankar and Mahdi Erfanian and Abolfazl Asudeh',
 'Chen2024-TernaryEmbedding': 'Jiayi Chen and Chen Wu and Shaoqun Zhang and Nan Li and '
                               'Liangjie Zhang and Qi Zhang',
 'Fan2024-ResilientEfficient': 'Xiaojing Fan and Chunliang Tao',
 'Kawamura2025-BitTTS': 'Masaya Kawamura and Takuya Hasumi and Yuma Shirahata and Ryuichi Yamamoto',
 'Ye2025-DBellQuant': 'Zijian Ye and Wei Huang and Yifei Yu and Tianhe Ren and Zhongrui Wang and Xiaojuan Qi',
 'Hoang2025-OutputAlign1bit': 'Hoang Anh Dung and Cuong Pham and Cuong Nguyen and Trung Le and '
                               'Thanh-Toan Do and Jianfei Cai',
 'Huang2025-Tequila': 'Hong Huang and Decheng Wu and Rui Cen and Guanghua Yu and Zonghang Li and '
                       'Kai Liu and Jianchen Zhu and Peng Chen and Xue Liu and Dapeng Wu',
 'Vaidhya2025-Spectra11': 'Tejas Vaidhya and Ayush Kaushal and Vineet Jain and Francis Couture-Harpin and '
                           'Prashant Shishodia and Majid Behbahani and Yuriy Nevmyvaka and Irina Rish',
 'Ardakani2025-LLMPi': 'Mahsa Ardakani and Jinendra Malekar and Ramtin Zand',
 'Lee2025-LittleBit': 'Banseok Lee and Dongkyu Kim and Youngcheon You and Youngmin Kim',
 'Liu2025-SurveyBNNLLM': 'Liangdong Liu and Zhitong Zheng and Cong Wang and Tianhuang Su and Zhenyu Yang',
 'Ma2025-BitNet2B4T': 'Shuming Ma and Hongyu Wang and Shaohan Huang and Xingxing Zhang and '
                       'Ying Hu and Ting Song and Yan Xia and Furu Wei',
 'Wang2025-MoTE': 'Hongyu Wang and Jiayu Xu and Ruiping Wang and Yan Feng and Yitao Zhai and '
                   'Peng Pei and Xunliang Cai and Xilin Chen',
 'Nielsen2025-ContinualQAT': 'Jacob Nielsen and Peter Schneider-Kamp and Lukas Galke',
 'Yan2025-PT2LLM': 'Xianglong Yan and Chengzhu Bao and Zhiteng Li and Tianao Zhang and Kaicheng Yang and '
                    'Haotong Qin and Ruobing Xie and Xingwu Sun and Yulun Zhang',
 'Xiao2025-PTQTP': 'He Xiao and Runming Yang and Qingyao Yang and Wendong Xu and Zhen Li and '
                    'Yupeng Su and Zhengwu Liu and Hongxia Yang and Ngai Wong',
 'Liu2025-ParetoQ': 'Zechun Liu and Changsheng Zhao and Hanxian Huang and Sijia Chen and Jing Zhang and '
                     'Jiawei Zhao and Scott Roy and Lisa Jin and Yunyang Xiong and Yangyang Shi and Lin Xiao and '
                     'Yuandong Tian and Bilge Soran and Raghuraman Krishnamoorthi and Tijmen Blankevoort and Vikas Chandra',
 'Panferov2025-QuEST': 'Andrei Panferov and Jiale Chen and Soroush Tabesh and Roberto L. Castro and '
                        'Mahdi Nikdan and Dan Alistarh',
 'Oh2025-TSAR': 'Hyunwoo Oh and KyungIn Nam and Rajat Bhattacharjya and Hanning Chen and Tamoghno Das and '
                 'Sanggeon Yun and Suyeon Jang and Andrew Ding and Nikil Dutt and Mohsen Imani',
 'Tabesh2025-CAGE': 'Soroush Tabesh and Mher Safaryan and Andrei Panferov and Alexandra Volkova and Dan Alistarh',
 'Xu2025-TeLLMe': 'Ye Qiao and Zhiheng Chen and Yifan Zhang and Yian Wang and Sitao Huang',
 'Chen2025-TerEffic': 'Chenyang Yin and Zhenyu Bai and Pranav Venkatram and Shivam Aggarval and '
                       'Zhaoying Li and Tulika Mitra',
 'Tu2025-Rethink1bitOpt': 'Zhijun Tu and Jian Li and Yuanyuan Xi and Siqi Liu and Chuanjian Liu and '
                           'Hanting Chen and Jie Hu and Yunhe Wang',
 'Wang2025-BitNetJMLR': 'Hongyu Wang and Shuming Ma and Lingxiao Ma and Lei Wang and '
                         'Wenhui Wang and Li Dong and Shaohan Huang and Huaijie Wang and '
                         'Jilong Xue and Ruiping Wang and Yi Wu and Furu Wei',
 'Wang2025-BitNetCPP': 'Jinheng Wang and Hansong Zhou and Ting Song and Shijie Cao and Yan Xia and '
                        'Ting Cao and Jianyu Wei and Shuming Ma and Hongyu Wang and Furu Wei',
 'Wang2025-BitNetV2': 'Hongyu Wang and Shuming Ma and Furu Wei',
 'Wang2025-BitVLA': 'Hongyu Wang and Chuyan Xiong and Ruiping Wang and Xilin Chen',
 'Anon2025-BinaryWA-PTQ': 'Siqing Song and Chuang Wang and Ruiqi Wang and Yi Yang and Xu-Yao Zhang',
 'Anon2025-DoubleBinaryFactorization': 'Vladimír Boža and Vladimír Macko',
 'Wu2025-BitNetDistillation': 'Xun Wu and Shaohan Huang and Wenhui Wang and Ting Song and Li Dong and '
                               'Yan Xia and Furu Wei',
 'Zhang2025-BitROM': 'Wenlun Zhang and Xinyu Li and Shimpei Ando and Kentaro Yoshioka',
 'Gu2025-BTCLLM': 'Hao Gu and Lujun Li and Hao Wang and Lei Wang and Zheyu Wang and Bei Liu and '
                   'Jiacheng Liu and Qiyuan Zhu and Sirui Han and Yike Guo',
 'Anon2025-CPUvsGPU': 'Haolin Zhang and Jeff Huang',
 'Anon2025-CompressionScalingLaws': 'Elias Frantar and Utku Evci and Wonpyo Park and Neil Houlsby and Dan Alistarh',
 'Chen2025-HBLLM': 'Ningning Chen and Weicai Ye and Ying Jiang',
 'Anon2025-STE-ZerothOrder': 'Ningfeng Yang and Tor M. Aamodt',
 'Chen2025-LoTAQAF': 'Junyu Chen and Junzhuo Li and Zhen Peng and Wenjie Wang and Yuxiang Ren and '
                      'Long Shi and Xuming Hu',
 'Hao2025-LowPrecTrainingSurvey': 'Zhiwei Hao and Jianyuan Guo and Li Shen and Yong Luo and Han Hu and '
                                   'Guoxia Wang and Dianhai Yu and Yonggang Wen and Dacheng Tao',
 'Anon2025-MultiBoolean': 'Ba-Hien Tran and Van Minh Nguyen',
 'Malekar2025-PIMLLM': 'Jinendra Malekar and Peyton Chandarana and Md Hasibul Amin and '
                        'Mohammed E. Elbtity and Ramtin Zand',
 'Anon2025-ProgBinPruning': 'Xianglong Yan and Tianao Zhang and Zhiteng Li and Haotong Qin and Yulun Zhang',
 'Zhao2025-PTQ161': 'Jiaqi Zhao and Miao Zhang and Ming Wang and Yuzhang Shang and Kaihao Zhang and '
                     'Weili Guan and Yaowei Wang and Min Zhang',
 'Xia2025-SDQLLM': 'Junhao Xia and Ming Zhao and Limin Xiao and Xiujun Zhang',
 'Anon2025-TENET': 'Zhirui Huang and Rui Ma and Shijie Cao and Ran Shu and Ian Wang and Ting Cao and '
                    'Chixiao Chen and Yongqiang Xiong',
 'Anon2025-VLMTernarization': 'Ben Crulis and Cyril De Runz and Barthelemy Serres and Gilles Venturini',
 'Anon2025-OneBitASR': 'Zhaoqing Li and Haoning Xu and Zengrui Jin and Lingwei Meng and Tianzi Wang and '
                        'Huimeng Wang and Youjun Chen and Mingyu Cui and Shujie Hu and Xunying Liu',
 'Connor2025-UltraQuantisation': 'Richard Connor and Alan Dearle and Ben Claydon',
 'Huang2026-Sherry': 'Hong Huang and Decheng Wu and Qiangqiang Hu and Guanghua Yu and Jinhai Yang and '
                      'Jianchen Zhu and Xue Liu and Dapeng Wu',
 'Li2026-BitNetTextEmbeddings': 'Zhen Li and Xin Huang and Liang Wang and Nan Yang and Ting Song and '
                                 'Yan Xia and Xun Wu and Shaohan Huang and Huishuai Zhang and Furu Wei and Dongyan Zhao',
 'Anon2026-Litespark': 'Nii Osae Osae Dade and Tony Morri and Sayandip Pal and Moinul Hossain Rahat and Rickston Pinto',
 'Anon2026-NativeTernary': 'Maharshi Savdhariya',
 'Song2026-LBLLM': 'Siqing Song and Chuang Wang and Yong Lang and Yi Yang and Xu-Yao Zhang',
 'Nargund2026-TernaryLM': 'Nisharg Nargund and Priyesh Shukla',
 'Zhang2026-SparseBitNet': 'Di Zhang and Xun Wu and Shaohan Huang and Yudong Wang and Hanyong Shao and '
                            'Yingbo Hao and Zewen Chi and Li Dong and Ting Song and Yan Xia and '
                            'Zhifang Sui and Furu Wei',
 'Zhao2026-TWLA': 'Zhixiong Zhao and Zukang Xu and Zhixuan Chen and Xing Hu and Zhe Jiang and Dawei Yang',
 'Zuo2026-FairyFuse': 'Fei Zuo and Xiaoyan Xi and Quanyi Zeng and Feiyu Wang and Ho Fai Leung',
 'Wang2026-CATQ': 'Shigeng Wang and Chao Li and Yangyuxuan Kang and Jiawei Fan and Anbang Yao',
 'Anon2026-EveryBitCounts': 'Sayak Chakrabarti and Toniann Pitassi and Josh Alman',
 'Anon2026-ExpressivePowerWQ': 'Shao-Qun Zhang',
 'Wang2026-HESTIA': 'Guoan Wang and Feiyu Wang and Zongwei Lv and Yikun Zong and Tong Yang',
 'Anon2026-HGF': 'David Alejandro Trejo Pizzo',
 'Chong2026-NanoQuant': 'Hyochan Chong and Dongkyu Kim and Changdong Kim and Minseop Choi',
 'You2026-RaBiT': 'Youngcheon You and Banseok Lee and Minseop Choi and Seonyoung Kim and Hyochan Chong and '
                   'Changdong Kim and Youngmin Kim and Dongkyu Kim',
 'Zagitov2026-HARP': 'Artur Zagitov and Gleb Molodtsov and Aleksandr Beznosikov',
 'Pavlov2026-InfluenceRotations': 'Gorgi Pavlov',
 'Zhang2026-pQuant': 'Wenzheng Zhang and Bingzheng Liu and Yang Hu and Xiaoying Bai and '
                      'Wentao Zhang and Bin Cui',
 'Wang2026-LCQAT': 'Haoyu Wang and Xingyu Yu and Haiyan Zhao and Fengxiang Wang and Xu Han',
 'Alimaskina2026-ExtremeReasoning': 'Ekaterina Alimaskina and Darya Rudas and Denis Shveykin and '
                                     'Gleb Molodtsov and Pavel Vasiliev and Aleksandr Beznosikov',
 'Zhao2026-BWLA': 'Zhixiong Zhao and Zukang Xu and Dawei Yang',
 'Xu2026-FittingNotEnough': 'Yuzhuang Xu and Xu Han and Yuxuan Li and Pengzhan Li and Wanxiang Che',
 'Wang2025-Fairy2i': 'Feiyu Wang and Xinyu Tan and Bokai Huang and Yihao Zhang and Guoan Wang and '
                      'Peizhuang Cong and Tong Yang',
 'Maskey2026-1BitWonder': 'Sohir Maskey and Constantin Eichenberg and Johannes Messner and Douglas Orr',
 'Li2025-ICQuant': 'Xinlin Li and Osama Hanna and Christina Fragouli and Suhas Diggavi',
 'Wang2025-TZLLM': 'Xunjie Wang and Jiacheng Shi and Zihan Zhao and Yang Yu and Zhichao Hua and Jinyu Gu',
 'Shan2025-Platinum': 'Haoxuan Shan and Cong Guo and Chiyue Wei and Feng Cheng and Junyao Zhang and '
                       'Hai Li and Yiran Chen',
 'Li2025-VecLUT': 'Xiangyu Li and Chengyu Yin and Weijun Wang and Jianyu Wei and Ting Cao and Yunxin Liu',
 'Guan2026-TOM': 'Hongyi Guan and Yijia Zhang and Wenqiang Wang and Yizhao Gao and Shijie Cao and '
                  'Chen Zhang and Ningyi Xu',
 'Qiao2025-TeLLMev2': 'Ye Qiao and Zhiheng Chen and Yifan Zhang and Yian Wang and Sitao Huang',
 'Jorgensen2025-ResourceEfficientLMs': 'Tollef Emil Jørgensen',
 'Aman2025-BitMar': 'Euhid Aman and Esteban Carlin and Hsing-Kuo Pao and Giovanni Beltrame and '
                     'Ghaluh Indah Permata Sari and Yie-Tarng Chen',
 'Chen2025-R2Q': 'Jiayi Chen and Jieqi Shi and Jing Huo and Chen Wu',
 'Zhang2026-EdgeRazor': 'Shu-Hao Zhang and Le-Tong Huang and Xiang-Sheng Deng and Xin-Yi Zou and Chen Wu and '
                         'Nan Li and Shao-Qun Zhang and Zhi-Hua Zhou',
 'Dehghankar2026-RSRcore': 'Mohsen Dehghankar and Abolfazl Asudeh',
 'Grainge2025-TeTRAVPR': 'Oliver Grainge and Michael Milford and Indu Bodala and '
                          'Sarvapali D. Ramchurn and Shoaib Ehsan',
 'Wang2025-iFairy': 'Feiyu Wang and Guoan Wang and Yihao Zhang and Shengfan Wang and Weitao Li and '
                     'Bokai Huang and Shimao Chen and Zihan Jiang and Rui Xu and Tong Yang',
 'Ganesaraja2026-TernaryMamba': 'Ramprasath Ganesaraja and Sahil Dilip Panse and Swathika N',
 'Zhang2025-TernaryCLIP': 'Shu-Hao Zhang and Wei-Cheng Tang and Chen Wu and Peng Hu and Nan Li and '
                           'Liang-Jie Zhang and Qi Zhang and Shao-Qun Zhang',
 'Steinmetz2025-ExtraRMSNorm': 'Cody Steinmetz and Gavin Childress and Aaron Herbst and Gavin Jones and '
                                'Jasdeep Singh and Eli Vang and Keagan Weinstock',
 'Ortega2024-PIMAI': 'Cristobal Ortega and Yann Falevoz and Renaud Ayrignac',
 'Liu2023-BinTernNLG': 'Zechun Liu and Barlas Oğuz and Yangyang Shi',
 'Wei2024-TMAC': 'Jianyu Wei and Shijie Cao and Ting Cao and Lingxiao Ma and Lei Wang and '
                  'Yanyong Zhang and Mao Yang',
 'Ji2024-BMTBAT': 'Yuhao Ji and Chao Fang and Shaobo Ma and Haikuo Shao and Zhongfeng Wang',
 'Xu2024-CRVQ': 'Yuzhuang Xu and Shiyu Ji and Qingfu Zhu and Wanxiang Che',
 'Edalati2024-OAC': 'Ali Edalati and Alireza Ghaffari and Mahsa Ghazvini Nejad and Lu Hou and '
                     'Boxing Chen and Masoud Asgharian and Vahid Partovi Nia',
 'Malhotra2025-ReTern': 'Akul Malhotra and Sumeet Kumar Gupta',
 'Xiao2025-LieQ': 'He Xiao and Qingyao Yang and Dirui Xie and Wendong Xu and Zunhai Su and '
                   'Runming Yang and Haobo Liu and Wenyong Zhou and Zhengwu Liu and Ngai Wong',
 'Georganas2025-UltraLowBitKernels': 'Evangelos Georganas and Dhiraj Kalamkar and Alexander Heinecke and Pradeep Dubey',
 'Qi2025-DeltaLLM': 'Jiawen Qi and Chang Gao and Zhaochun Ren and Qinyu Chen',
 'Zhang2025-PDSwap': 'Yifan Zhang and Zhiheng Chen and Ye Qiao and Sitao Huang',
 'Sajid2026-BitRL': 'Md. Ashiq Ul Islam Sajid and Mohammad Sakib Mahmood and Md. Tareq Hasan and '
                     'Md Abdur Rahim and Rafat Ara and Md. Arafat Hossain',
 'Geens2026-LUTAccelDesign': 'Robin Geens and Joran Heldens and Joren Dumoulin and Marian Verhelst',
 'Lin2026-VitaLLM': 'Zi-Wei Lin and Tian-Sheuan Chang',
 'Kang2026-BitTP': 'Mincheol Kang and Hyunjin Lim and Bomin Kang and Daehee Park',
 'Abdalla2026-SAGEPTQ': 'Rayyan Abdalla and Amir Hussein and Min Wu and Dinesh Manocha',
}
# Extra bibtex fields for entries whose identifier the arXiv-regex path above cannot
# supply (a JMLR-only record with no matching preprint id), sourced from the venue's own
# bibtex record rather than guessed.
EXTRA_FIELDS = {
 'Wang2025-BitNetJMLR': [('volume', '{26}'), ('number', '{125}'), ('pages', '{1--29}'),
                          ('url', '{http://jmlr.org/papers/v26/24-2050.html}')],
}

# Published-version identifier for every venue record, so a venue entry never points at
# its arXiv preprint: a DOI where the venue registers one (Crossref-verified, exact title
# match), otherwise the venue's own page (PMLR, NeurIPS proceedings, OpenReview).
VENUE_LINK = {
 'Abdelmaksoud2025-ADiP': ('doi', '10.1109/OJSSCS.2026.3684844'),
 'Bhatnagar2025-LUQ': ('url', 'https://openreview.net/forum?id=3eK6U6ZiSp'),
 'Wang2026-MemeBQ': ('doi', '10.1609/aaai.v40i31.39881'),
 'Aman2025-BitMar': ('doi', '10.18653/v1/2025.babylm-main.11'),
 'Anon2025-BinaryWA-PTQ': ('doi', '10.18653/v1/2025.findings-acl.459'),
 'Anon2025-DoubleBinaryFactorization': ('url', 'https://openreview.net/forum?id=k5kUKoewdQ'),
 'Anon2025-MultiBoolean': ('url', 'https://openreview.net/forum?id=r0CH5dF3Se'),
 'Anon2025-OneBitASR': ('doi', '10.21437/interspeech.2025-18'),
 'Anon2025-STE-ZerothOrder': ('doi', '10.52202/085713-5579'),
 'Ansar2024-BEExformer': ('doi', '10.1109/tsusc.2026.3666456'),
 'Ardakani2025-LLMPi': ('doi', '10.1109/cvprw67362.2025.00634'),
 'Bai2021-BinaryBERT': ('doi', '10.18653/v1/2021.acl-long.334'),
 'Chen2024-DBLLM': ('doi', '10.18653/v1/2024.findings-acl.516'),
 'Chen2024-EfficientQAT': ('doi', '10.18653/v1/2025.acl-long.498'),
 'Chen2025-HBLLM': ('doi', '10.52202/085713-5137'),
 'Chen2025-LoTAQAF': ('doi', '10.52202/085713-3574'),
 'Chong2026-NanoQuant': ('url', 'https://openreview.net/forum?id=qiZDlnvWTR'),
 'Courbariaux2015-BinaryConnect': ('url', 'https://papers.nips.cc/paper_files/paper/2015/hash/3e15cc11f979ed25912dff5b0669f2cd-Abstract.html'),
 'Dehghankar2024-EfficientMatmul': ('url', 'https://proceedings.mlr.press/v267/dehghankar25a.html'),
 'Dong2024-STBLLM': ('url', 'https://openreview.net/forum?id=6XUSDvBFkV'),
 'Du2024-BitDistiller': ('doi', '10.18653/v1/2024.acl-long.7'),
 'Edalati2024-OAC': ('doi', '10.1609/aaai.v39i16.33807'),
 'Fan2024-ResilientEfficient': ('doi', '10.1145/3719384.3719447'),
 'Geens2026-LUTAccelDesign': ('doi', '10.1109/ispass69572.2026.00048'),
 'Gong2024-SurveyLowbit': ('doi', '10.1016/j.neunet.2025.107856'),
 'Grainge2025-TeTRAVPR': ('doi', '10.1109/lra.2025.3585715'),
 'Gu2025-BTCLLM': ('doi', '10.18653/v1/2026.acl-long.1066'),
 'Hao2025-LowPrecTrainingSurvey': ('doi', '10.1109/tpami.2026.3718968'),
 'Huang2024-BiLLM': ('url', 'https://proceedings.mlr.press/v235/huang24q.html'),
 'Huang2026-Sherry': ('doi', '10.18653/v1/2026.acl-long.513'),
 'Ji2024-BMTBAT': ('doi', '10.1145/3676536.3676733'),
 'Jo2024-BinaryMoS': ('url', 'https://papers.nips.cc/paper_files/paper/2024/hash/f89221edad5a6a4a54fcf247cb37cd62-Abstract-Conference.html'),
 'Kaushal2024-Spectra': ('url', 'https://openreview.net/forum?id=TJo6aQb7mK'),
 'Kawamura2025-BitTTS': ('doi', '10.21437/interspeech.2025-1122'),
 'Kim2023-TSLD': ('url', 'https://papers.nips.cc/paper_files/paper/2023/hash/8342218a4ec08b8c19661725e9cd6c0b-Abstract-Conference.html'),
 'Kumar2024-ScalingLawsPrecision': ('url', 'https://openreview.net/forum?id=wg1PCg3CUP'),
 'Lee2025-LittleBit': ('url', 'https://openreview.net/forum?id=zJzu9evD5K'),
 'Li2024-ARBLLM': ('url', 'https://openreview.net/forum?id=ZU8OdDLTts'),
 'Li2025-ICQuant': ('url', 'https://openreview.net/forum?id=m6nBgFSMTL'),
 'Li2025-VecLUT': ('doi', '10.1145/3745756.3809200'),
 'Liu2023-BinTernNLG': ('doi', '10.18653/v1/2023.acl-long.5'),
 'Liu2025-ParetoQ': ('doi', '10.52202/085713-3055'),
 'Malhotra2025-ReTern': ('doi', '10.1109/tvlsi.2025.3585043'),
 'Malinovskii2024-PVTuning': ('url', 'https://papers.nips.cc/paper_files/paper/2024/hash/091166620a04a289c555f411d8899049-Abstract-Conference.html'),
 'Nielsen2024-Reloaded': ('doi', '10.1007/978-3-031-66705-3_20'),
 'Nielsen2025-ContinualQAT': ('doi', '10.18653/v1/2025.findings-acl.694'),
 'Oh2025-TSAR': ('doi', '10.23919/date69613.2026.11539096'),
 'Panferov2025-QuEST': ('url', 'https://proceedings.mlr.press/v267/panferov25a.html'),
 'Qin2022-BiBERT': ('url', 'https://openreview.net/forum?id=5xEgrl_5FAJ'),
 'Rastegari2016-XNORNet': ('doi', '10.1007/978-3-319-46493-0_32'),
 'Sajid2026-BitRL': ('doi', '10.1109/fet68771.2026.11601600'),
 'Shan2025-Platinum': ('doi', '10.1109/asp-dac66049.2026.11420289'),
 'Shang2023-PBLLM': ('url', 'https://openreview.net/forum?id=BifeBRhikU'),
 'Song2026-LBLLM': ('doi', '10.18653/v1/2026.acl-long.1640'),
 'Tabesh2025-CAGE': ('url', 'https://openreview.net/forum?id=Fubm1TtWeo'),
 'Tang2024-BiMamba': ('url', 'https://openreview.net/forum?id=CKQ4AgoRQm'),
 'Tu2025-Rethink1bitOpt': ('url', 'https://openreview.net/forum?id=xdS18gI4e8'),
 'Wang2025-BitNetCPP': ('doi', '10.18653/v1/2025.acl-long.457'),
 'Wang2025-TZLLM': ('doi', '10.1145/3767295.3769334'),
 'Wang2026-CATQ': ('url', 'https://openreview.net/forum?id=9uZJLXt7fq'),
 'Wang2026-LCQAT': ('url', 'https://openreview.net/forum?id=CYNip2SNsg'),
 'Wei2024-TMAC': ('doi', '10.1145/3689031.3696099'),
 'Xia2025-SDQLLM': ('doi', '10.3233/faia251342'),
 'Xiao2025-LieQ': ('doi', '10.18653/v1/2026.findings-acl.771'),
 'Xu2024-CRVQ': ('doi', '10.1162/tacl.a.45'),
 'Xu2024-OneBit': ('url', 'https://papers.nips.cc/paper_files/paper/2024/hash/7a7a3f53faafc0161be0fcb57e5fa078-Abstract-Conference.html'),
 'Yan2025-PT2LLM': ('url', 'https://openreview.net/forum?id=7QZanjCD6M'),
 'You2026-RaBiT': ('url', 'https://openreview.net/forum?id=BypcZOrSUV'),
 'Zhang2025-BitROM': ('doi', '10.1109/asp-dac66049.2026.11420813'),
 'Zhao2024-DQT': ('url', 'https://proceedings.mlr.press/v304/zhao26b.html'),
 'Zhao2025-PTQ161': ('doi', '10.18653/v1/2025.acl-long.225'),
 'Zhao2026-BWLA': ('doi', '10.18653/v1/2026.acl-long.880'),
 'Zhao2026-TWLA': ('url', 'https://openreview.net/forum?id=s1WSLFmnr8'),
}
# Published title where it differs from the arXiv title.
VENUE_TITLE = {
 'Kaushal2024-Spectra': 'Surprising Effectiveness of Pretraining Ternary Language Model at Scale',
 'Tang2024-BiMamba': 'Bi-Mamba: Towards Accurate 1-Bit State Space Model',
 'You2026-RaBiT': 'RaBiT: Residual Aware Binarization Training for Accurate and Efficient LLMs',
}

def clean_title(t):
    t = re.sub(r'\s+', ' ', t).strip().strip('.')
    if t.isupper() and len(t) > 8:
        t = t.title().replace('Llm', 'LLM').replace('Llms', 'LLMs').replace('Bert', 'BERT')
    return t

def bib_entry(rid):
    r = inv[rid]; lf = r['local_file']
    arx, rawt = refs.get(lf, ('', ''))
    if lf in ARXIV_FIX:
        arx = ('arXiv:' + ARXIV_FIX[lf]) if ARXIV_FIX[lf] else ''
    m = re.search(r'(\d{4}\.\d{4,5})', arx or '')
    aid = m.group(1) if m else ''
    title = TITLE_FIX.get(lf) or clean_title(rawt) or rid
    yr = re.sub(r'\D', '', r['year'])[:4] or r['year']
    fa = r['first_author']
    author = AUTHOR_FIX.get(rid) or ((fa + ' and others') if fa and fa not in ('NR', 'Anon', '') else '{Author list --- fill from PDF}')
    ven = r['venue']
    fld = [('title', '{{%s}}' % title), ('author', '{%s}' % author), ('year', '{%s}' % yr)]
    etype = 'misc'
    for k, j in VJ.items():
        if k in ven:
            etype = 'article'; fld.append(('journal', '{%s}' % j)); break
    else:
        for k, bt in VC.items():
            if k in ven:
                etype = 'inproceedings'; fld.append(('booktitle', '{%s}' % bt)); break
    # The year field of a venue record is the venue's year (e.g. an arXiv 2024 paper at ICLR
    # 2025 prints as 2025); Table 1 keeps the first-public year from the inventory instead.
    if etype != 'misc':
        vy = re.search(r'(20\d\d)', ven) or re.search(r'[A-Za-z](\d\d)(?!\d)', ven)
        if vy:
            vyr = vy.group(1) if len(vy.group(1)) == 4 else '20' + vy.group(1)
            fld[2] = ('year', '{%s}' % vyr)
    if etype == 'misc':
        if aid:
            fld += [('eprint', '{%s}' % aid), ('archivePrefix', '{arXiv}'),
                    ('primaryClass', '{cs.LG}'), ('note', '{arXiv:%s}' % aid)]
            # every arXiv record has a registered DataCite DOI of this exact form
            fld.append(('doi', '{10.48550/arXiv.%s}' % aid))
            fld.append(('url', '{https://arxiv.org/abs/%s}' % aid))
        else:
            fld.append(('howpublished', '{%s}' % (ven or 'preprint')))
    else:
        if rid in VENUE_TITLE:
            fld[0] = ('title', '{{%s}}' % VENUE_TITLE[rid])
        kind, val = VENUE_LINK.get(rid, (None, None))
        if kind == 'doi':
            fld.append(('doi', '{%s}' % val))
            fld.append(('url', '{https://doi.org/%s}' % val))
        elif kind == 'url':
            fld.append(('url', '{%s}' % val))
    fld += EXTRA_FIELDS.get(rid, [])
    out = ['@%s{%s,' % (etype, rid)] + ['  %-14s = %s,' % kv for kv in fld]
    out[-1] = out[-1].rstrip(',')
    return '\n'.join(out + ['}'])

WEB = {
 'web-microsoftBitNet': '@misc{web-microsoftBitNet,\n  title  = {{bitnet.cpp: Official Inference Framework for 1-bit LLMs}},\n  author = {{Microsoft}},\n  year   = {2026},\n  howpublished = {\\url{https://github.com/microsoft/BitNet}},\n  note   = {accessed 2026-09-03}\n}',
 'web-falconEdge': '@misc{web-falconEdge,\n  title  = {{Falcon-Edge: Powerful, Universal, Fine-tunable 1.58bit Language Models}},\n  author = {{Falcon-LLM Team, TII}},\n  year   = {2025},\n  howpublished = {\\url{https://huggingface.co/blog/tiiuae/falcon-edge}},\n  note   = {accessed 2026-09-03}\n}',
 'web-bitnet2b4tCard': '@misc{web-bitnet2b4tCard,\n  title  = {{microsoft/bitnet-b1.58-2B-4T Model Card}},\n  author = {{Microsoft}},\n  year   = {2025},\n  howpublished = {\\url{https://huggingface.co/microsoft/bitnet-b1.58-2B-4T}},\n  note   = {accessed 2026-09-03}\n}',
 'web-bitnetIssue608': '@misc{web-bitnetIssue608,\n  title  = {{Current bitnet-b1.58-2B-4T checkpoints contain all-zero MLP weight tensors (model generates garbage), GitHub issue \\#608}},\n  author = {{grave0x}},\n  year   = {2026},\n  howpublished = {\\url{https://github.com/microsoft/BitNet/issues/608}},\n  note   = {opened 2026-08-11, accessed 2026-09-14}\n}',
}
WEB_YEAR = {'web-microsoftBitNet': 2026, 'web-falconEdge': 2025, 'web-bitnet2b4tCard': 2025,
            'web-bitnetIssue608': 2026}
# Cited for context only (archived under papers/ or papers/_web/, not in data/inventory.csv
# and not counted in the corpus). CAGE is here because it targets 3 and 4 bits only.
def _misc(key, title, author, year, how, note):
    return ('@misc{%s,\n  title  = {{%s}},\n  author = {%s},\n  year   = {%d},\n'
            '  howpublished = {\\url{%s}},\n  note   = {%s}\n}' % (key, title, author, year, how, note))
def _arxiv(key, title, author, year, aid):
    return ('@misc{%s,\n  title  = {{%s}},\n  author = {%s},\n  year   = {%d},\n  eprint = {%s},\n'
            '  archivePrefix = {arXiv},\n  note   = {arXiv:%s},\n  url    = {https://arxiv.org/abs/%s}\n}'
            % (key, title, author, year, aid, aid, aid))
CONTEXT = {
 'Tabesh2025-CAGE': (2026, '@inproceedings{Tabesh2025-CAGE,\n  title  = {{CAGE: Curvature-Aware Gradient Estimation for Accurate Quantization-Aware Training}},\n  author = {Soroush Tabesh and Mher Safaryan and Andrei Panferov and Alexandra Volkova and Dan Alistarh},\n  year   = {2026},\n  booktitle = {Proceedings of Machine Learning and Systems (MLSys)},\n  url    = {https://openreview.net/forum?id=Fubm1TtWeo}\n}'),
 'Dettmers2023-QLoRA': (2023, _arxiv('Dettmers2023-QLoRA', 'QLoRA: Efficient Finetuning of Quantized LLMs', 'Tim Dettmers and Artidoro Pagnoni and Ari Holtzman and Luke Zettlemoyer', 2023, '2305.14314')),
 'Frantar2023-GPTQ': (2023, '@inproceedings{Frantar2023-GPTQ,\n  title  = {{GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers}},\n  author = {Elias Frantar and Saleh Ashkboos and Torsten Hoefler and Dan Alistarh},\n  year   = {2023},\n  booktitle = {International Conference on Learning Representations (ICLR)},\n  url    = {https://arxiv.org/abs/2210.17323}\n}'),
 'Lin2023-AWQ': (2023, _arxiv('Lin2023-AWQ', 'AWQ: Activation-aware Weight Quantization for On-Device LLM Compression and Acceleration', 'Ji Lin and Jiaming Tang and Haotian Tang and Shang Yang and Wei-Ming Chen and Wei-Chen Wang and Guangxuan Xiao and Xingyu Dang and Chuang Gan and Song Han', 2023, '2306.00978')),
 'web-lmEval': (2026, _misc('web-lmEval', 'lm-evaluation-harness, commit b954108', '{EleutherAI}', 2026, 'https://github.com/EleutherAI/lm-evaluation-harness', 'accessed 2026-11-30')),
 'web-llamacppKQuants': (2023, _misc('web-llamacppKQuants', 'k-quants, llama.cpp pull request \\#1684', '{ikawrakow}', 2023, 'https://github.com/ggml-org/llama.cpp/pull/1684', 'accessed 2026-11-30')),
 'web-qwen25ggufCard': (2024, _misc('web-qwen25ggufCard', 'Qwen/Qwen2.5-1.5B-Instruct-GGUF Model Card', '{Qwen Team}', 2024, 'https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF', 'accessed 2026-12-01')),
 'web-falcon3Card': (2025, _misc('web-falcon3Card', 'tiiuae/Falcon3-1B-Instruct-1.58bit Model Card', '{Technology Innovation Institute}', 2025, 'https://huggingface.co/tiiuae/Falcon3-1B-Instruct-1.58bit', 'accessed 2026-11-30')),
 'web-bitnetIssue588': (2026, _misc('web-bitnetIssue588', 'BitNet FFN uses SILU instead of ReLU\\textsuperscript{2}, GitHub issue \\#588', '{hmeiland}', 2026, 'https://github.com/microsoft/BitNet/issues/588', 'opened 2026-07-19, accessed 2026-11-30')),
}
WEB.update({k: v for k, (_, v) in CONTEXT.items()})
WEB_YEAR.update({k: y for k, (y, _) in CONTEXT.items()})

def entry_year(rid):
    if rid in WEB_YEAR:
        return WEB_YEAR[rid]
    yr = re.sub(r'\D', '', inv[rid]['year'])[:4]
    return int(yr) if yr.isdigit() else 0

# Grouped by year, newest first, alphabetically by citation key within a year. This is
# purely for human navigation of the .bib file: unsrtnat numbers the printed bibliography
# by order of first citation in the text (Section-standing convention), not by .bib file
# order, so this re-sort changes nothing in the compiled paper.
with open('references.bib', 'w', encoding='utf-8') as f:
    f.write('%% Auto-generated, grouped by year (newest first; alphabetical by key within a\n'
            '%% year). This ordering is for human navigation only -- unsrtnat numbers the\n'
            '%% printed bibliography by first-citation order in the text, not by file order.\n'
            '%% Every entry carries its full author list. Preprint records carry their arXiv DOI and\n'
            '%% abstract URL; venue records carry the published version\'s DOI or venue page instead.\n\n')
    all_ids = sorted(list(inv) + list(WEB), key=lambda rid: (-entry_year(rid), rid))
    cur_year = None
    for rid in all_ids:
        yr = entry_year(rid)
        if yr != cur_year:
            cur_year = yr
            f.write('%%%% ---------- %s ----------\n\n' % (yr if yr else 'undated'))
        f.write((WEB[rid] if rid in WEB else bib_entry(rid)) + '\n\n')
print('references.bib:', len(inv) + len(WEB), 'entries')

# ---------- unicode normalisation ----------
UNI = {'\u2014': '---', '\u2013': '--', '\u2192': '$\\rightarrow$', '\u2248': '$\\approx$',
       '\u2264': '$\\le$', '\u2265': '$\\ge$', '\u00d7': '$\\times$', '\u00b1': '$\\pm$',
       '\u2026': '\\ldots{}', '\u00b7': '$\\cdot$', '\u00b0': '\\textdegree{}',
       '\u223c': '$\\sim$', '\u00a0': '~', '\u201c': '``', '\u201d': "''",
       '\u2018': '`', '\u2019': "'", '\u03ba': '$\\kappa$', '\u03bb': '$\\lambda$',
       '\u03b1': '$\\alpha$', '\u03b2': '$\\beta$', '\u03b3': '$\\gamma$', '\u03bc': '$\\mu$',
       '\u03c3': '$\\sigma$', '\u0394': '$\\Delta$', '\u221e': '$\\infty$',
       '\u00b2': '\\textsuperscript{2}', '\u00bd': '1/2', '\u2011': '-', '\u2212': '$-$'}
def uni(s):
    for a, b in UNI.items():
        s = s.replace(a, b)
    return s

# British -> American spelling safety net (whole words / stems that occur in the drafts)
_SPELL = [('behaviour', 'behavior'), ('Behaviour', 'Behavior'), ('neighbourhood', 'neighborhood'),
          ('neighbour', 'neighbor'), ('colour', 'color'), ('favour', 'favor'), ('licence', 'license'),
          ('artefact', 'artifact'), ('modelling', 'modeling'), ('centre', 'center'),
          ('analysed', 'analyzed'), ('analysing', 'analyzing'), ('catalogue', 'catalog'),
          ('programme', 'program'),
          ('optimisation', 'optimization'), ('optimise', 'optimize'), ('optimised', 'optimized'),
          ('quantisation', 'quantization'), ('quantise', 'quantize'), ('quantised', 'quantized'),
          ('normalisation', 'normalization'), ('normalise', 'normalize'), ('normalised', 'normalized'),
          ('organisation', 'organization'), ('organise', 'organize'), ('organised', 'organized'),
          ('formalised', 'formalized'), ('generalise', 'generalize'), ('sparsif', 'sparsif')]
# 'analyse' -> 'analyze' cannot be a plain substring rule like the others above: "analyse" is
# itself a substring of "analyses", which is the plural of the noun "analysis" (unchanged in
# American English) and must NOT be rewritten to "analyzes" (the American verb form). A
# negative lookahead skips exactly that case while still catching the bare verb "analyse".
_ANALYSE_VERB = re.compile(r'\banalyse(?!s\b)')
def spell(s):
    for a, b in _SPELL:
        if a != b:
            s = s.replace(a, b)
    s = _ANALYSE_VERB.sub('analyze', s)
    return s

# ---------- md -> tex ----------
CITE_MAP = {'_web/microsoft-BitNet': 'web-microsoftBitNet', '_web/falcon-edge': 'web-falconEdge',
            '_web/bitnet-b1.58-2B-4T': 'web-bitnet2b4tCard',
            'methodology': 'sec:method', 'sec:repro': 'sec:repro',
            'fig:taxonomy': 'fig:taxonomy', 'fig:efficiency': 'fig:efficiency',
            'fig:timeline': 'fig:timeline', 'fig:datapath': 'fig:datapath',
            'fig:roadmap': 'fig:roadmap', 'fig:growth': 'fig:growth',
            'fig:heatmap': 'fig:heatmap', 'fig:effbits': 'fig:effbits',
            'fig:controlledpairs': 'fig:controlledpairs', 'fig:ste': 'fig:ste',
            'fig:weightyear': 'fig:weightyear', 'fig:systemsvenn': 'fig:systemsvenn',
            'tab:classification': 'tab:classification', 'tab:results': 'tab:results',
            'tab:acc-primary': 'tab:acc-primary', 'tab:acc-controlled': 'tab:acc-controlled',
            'tab:spectra-models': 'tab:spectra-models', 'tab:acc-pertask': 'tab:acc-pertask',
            'tab:card': 'tab:card', 'fig:framework': 'fig:framework', 'fig:evaldesign': 'fig:evaldesign', 'tab:spectra-tasks': 'tab:spectra-tasks', 'tab:memory': 'tab:memory', 'tab:gguf-acc': 'tab:gguf-acc', 'tab:gguf-paired': 'tab:gguf-paired', 'tab:bytes': 'tab:bytes',
            'tab:quant-cost': 'tab:quant-cost', 'tab:efficiency': 'tab:efficiency',
            'tab:repro-audit': 'tab:repro-audit', 'tab:gsm8k': 'tab:gsm8k'}
KNOWN = set(inv) | set(WEB)

def convert_inline(s):
    codes = []
    s = re.sub(r'`([^`]+)`', lambda m: codes.append(m.group(1)) or '\x00C%d\x00' % (len(codes) - 1), s)
    # GGUF / llama.cpp quant-format and kernel identifiers -> monospace, handled like
    # inline code so underscores are escaped and they read as identifiers, not prose.
    s = re.sub(r'\b(I2_S|TL[12]|Q\d+_K_[SML]|Q\d+_K|Q\d+_[01])\b',
               lambda m: codes.append(m.group(1)) or '\x00C%d\x00' % (len(codes) - 1), s)
    maths = []
    s = re.sub(r'\$[^$\n]+\$', lambda m: maths.append(m.group(0)) or '\x00M%d\x00' % (len(maths) - 1), s)
    # markdown links [text](https://...) -> \href{url}{text}; protected as an opaque
    # token BEFORE the citation-bracket regex below (which would otherwise try to read
    # "[text]" as a citation key) and before the character-escaping loop (which would
    # otherwise mangle the backslash/braces of \href itself).
    links = []
    def _link(m):
        text, url = m.group(1), m.group(2)
        for a, b in [('\\', '\\textbackslash{}'), ('&', '\\&'), ('%', '\\%'), ('#', '\\#'),
                     ('_', '\\_'), ('{', '\\{'), ('}', '\\}'), ('$', '\\$'),
                     ('~', '\\textasciitilde{}'), ('^', '\\textasciicircum{}')]:
            text = text.replace(a, b)
        url_safe = url.replace('%', '\\%').replace('#', '\\#').replace('_', '\\_').replace('&', '\\&')
        links.append('\\href{%s}{%s}' % (url_safe, text))
        return '\x00U%d\x00' % (len(links) - 1)
    s = re.sub(r'\[([^\]\n]+)\]\((https?://[^\s)]+)\)', _link, s)
    cites = []
    def _cite(m):
        keys = re.findall(r'\[([A-Za-z0-9_.:/\-]+)\]', m.group(0))
        mp = []
        for k in keys:
            if k in CITE_MAP:
                v = CITE_MAP[k]
                mp.append('REF:' + v if v.startswith(('sec:', 'fig:', 'tab:')) else v)
            elif k in KNOWN:
                mp.append(k)
        if not mp:
            return m.group(0)
        refs_ = [x[4:] for x in mp if x.startswith('REF:')]
        cts = [x for x in mp if not x.startswith('REF:')]
        parts = []
        if cts:
            parts.append('\\cite{%s}' % ','.join(cts))
        for r in refs_:
            parts.append('\\ref{%s}' % r)   # prose already supplies the word "Section" / "Fig." / "Table"
        cites.append(' '.join(parts))
        return '\x00K%d\x00' % (len(cites) - 1)
    s = re.sub(r'(\[[A-Za-z0-9_.:/\-]+\](?:[,;]?\s*\[[A-Za-z0-9_.:/\-]+\])*)', _cite, s)
    for a, b in [('\\', '\\textbackslash{}'), ('&', '\\&'), ('%', '\\%'), ('#', '\\#'),
                 ('_', '\\_'), ('{', '\\{'), ('}', '\\}'), ('$', '\\$'),
                 ('~', '$\\sim$'), ('^', '\\textasciicircum{}')]:   # '~' means "approximately" in our prose
        s = s.replace(a, b)
    s = uni(s)
    s = spell(s)
    s = s.replace('<=', '$\\le$').replace('>=', '$\\ge$')
    s = re.sub(r'->', '$\\\\rightarrow$', s)
    # straight double quotes -> LaTeX quotes
    s = re.sub(r'"([^"\n]+)"', r"``\1''", s)
    # four-digit year ranges -> en dash
    s = re.sub(r'\b((?:19|20)\d\d)-((?:19|20)\d\d)\b', r'\1--\2', s)
    s = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', s)
    s = re.sub(r'(?<![\*\w])\*([^*\n]+?)\*(?!\*)', r'\\emph{\1}', s)
    for i, c in enumerate(codes):
        cc = (c.replace('\\', '\\textbackslash{}').replace('_', '\\_').replace('{', '\\{')
                .replace('}', '\\}').replace('%', '\\%').replace('&', '\\&').replace('#', '\\#')
                .replace('$', '\\$').replace('~', '\\textasciitilde{}').replace('^', '\\textasciicircum{}'))
        s = s.replace('\x00C%d\x00' % i, '\\texttt{%s}' % cc)
    for i, c in enumerate(maths):
        s = s.replace('\x00M%d\x00' % i, c)
    for i, c in enumerate(cites):
        s = s.replace('\x00K%d\x00' % i, c)
    for i, c in enumerate(links):
        s = s.replace('\x00U%d\x00' % i, c)
    return s

def convert_file(path, tag):
    lines = open(path, encoding='utf-8').read().split('\n')
    out, i, in_code, in_list = [], 0, False, None
    while i < len(lines):
        ln = lines[i]
        if ln.strip().startswith('```'):
            out.append('\\end{verbatim}' if in_code else '\\begin{verbatim}')
            in_code = not in_code; i += 1; continue
        if in_code:
            out.append(ln); i += 1; continue
        st = ln.strip()
        if st.startswith('> '):
            i += 1; continue
        if not st:
            if in_list: out.append('\\end{%s}' % in_list); in_list = None
            out.append(''); i += 1; continue
        if st.startswith('|'):
            tbl = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                tbl.append(lines[i].strip()); i += 1
            # optional caption on a line after zero or more blank lines:
            #   "Table: {#tab:key} <text>"  -> a numbered \begin{table} float
            #   "Table*: <text>"            -> unnumbered \captionof* in a \begin{center}
            #   (none)                       -> the old unnumbered \begin{center} block
            cap = lbl = None
            star = False
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            mcap = re.match(r'^Table(\*?):\s*(.+)$', lines[j].strip()) if j < len(lines) else None
            if mcap:
                star = mcap.group(1) == '*'
                ctxt = mcap.group(2).strip()
                mlbl = re.match(r'^\{#(tab:[A-Za-z0-9_-]+)\}\s*(.+)$', ctxt)
                if mlbl:
                    lbl, ctxt = mlbl.group(1), mlbl.group(2).strip()
                cap = convert_inline(ctxt)
                i = j + 1
            is_dash_row = lambda r: re.match(r'^\|[\s:\-\|]+\|$', r)
            # the header's own separator row is always dropped; a SECOND dashes-only
            # row placed later in the table (by the .md author) is kept and rendered
            # as an explicit \midrule, e.g. to separate two groups of data rows.
            header_seen = False
            body = []
            for r in tbl:
                if is_dash_row(r):
                    if not header_seen:
                        header_seen = True  # this is the header/body separator; drop it
                    else:
                        body.append(r)  # a mid-table divider; keep as a marker
                    continue
                body.append(r)
            ncol = body[0].count('|') - 1
            cellrows = [[c.strip() for c in r.strip('|').split('|')] for r in body]
            maxw = [max((len(row[k]) for row in cellrows if k < len(row)), default=0)
                    for k in range(ncol)]
            # wide tables get wrapping columns (tabularx) so nothing overflows the text block;
            # narrow numeric tables keep their natural width.
            wide = sum(maxw) + 3 * ncol > 82 or any(w > 26 for w in maxw)
            if cap and not star:
                out.append('\\begin{table}[htbp]\\centering')
                out.append('\\caption{%s}' % cap)
                if lbl:
                    out.append('\\label{%s}' % lbl)
                out.append('\\footnotesize')
                close = '\\end{table}'
            else:
                # the minipage keeps an unnumbered table on the same page as its caption
                out.append('\\begin{center}\\begin{minipage}{\\linewidth}\\centering\\footnotesize')
                if cap and star:
                    out.append('\\captionof*{table}{\\footnotesize %s}\\par\\medskip' % cap)
                close = '\\end{minipage}\\end{center}'
            if wide:
                spec = ''.join('l' if w <= 10 else 'L' for w in maxw)
                if 'L' not in spec:
                    spec = 'L' * ncol
                out.append('\\begin{tabularx}{\\linewidth}{%s}\\toprule' % spec)
                endt = '\\bottomrule\\end{tabularx}'
            else:
                out.append('\\begin{tabular}{%s}\\toprule' % ('l' * ncol))
                endt = '\\bottomrule\\end{tabular}'
            for k, r in enumerate(body):
                if k > 0 and is_dash_row(r):
                    out.append('\\midrule')
                    continue
                cells = [convert_inline(c.strip()) for c in r.strip('|').split('|')]
                out.append(' & '.join(cells) + ' \\\\')
                if k == 0: out.append('\\midrule')
            out.append(endt + close)
            continue
        m = re.match(r'^(#{1,4})\s+(.*)', st)
        if m:
            if in_list: out.append('\\end{%s}' % in_list); in_list = None
            lvl = len(m.group(1))
            txt = re.sub(r'^\d+(\.\d+)*\.?\s*', '', m.group(2))
            txt = re.sub(r'^\u00a7\d+\s*', '', txt)
            txt = txt.replace('~', 'about ').replace('  ', ' ')   # no math in headings
            cmd = {1: 'section', 2: 'subsection', 3: 'subsubsection', 4: 'paragraph'}[lvl]
            lbl = ''
            if txt.strip() in ('Scope and Methodology', 'Scope and Corpus'):
                lbl = '\\label{sec:method}'
            elif 'Reproduction Study' in txt or 'Re-Evaluation' in txt or 'Re-evaluation' in txt:
                lbl = '\\label{sec:repro}'
            out.append('\\%s{%s}%s' % (cmd, convert_inline(txt), lbl))
            i += 1; continue
        m = re.match(r'^(\s*)([-*])\s+(.*)', ln)
        if m:
            if in_list != 'itemize':
                if in_list: out.append('\\end{%s}' % in_list)
                out.append('\\begin{itemize}'); in_list = 'itemize'
            out.append('  \\item ' + convert_inline(m.group(3))); i += 1; continue
        m = re.match(r'^(\s*)\d+\.\s+(.*)', ln)
        if m:
            if in_list != 'enumerate':
                if in_list: out.append('\\end{%s}' % in_list)
                out.append('\\begin{enumerate}'); in_list = 'enumerate'
            out.append('  \\item ' + convert_inline(m.group(2))); i += 1; continue
        # wrapped continuation of the current list item (indented, not a new marker)
        if in_list and re.match(r'^\s+\S', ln):
            out[-1] = out[-1].rstrip() + ' ' + convert_inline(st); i += 1; continue
        if in_list: out.append('\\end{%s}' % in_list); in_list = None
        out.append(convert_inline(st)); i += 1
    if in_list: out.append('\\end{%s}' % in_list)
    if in_code: out.append('\\end{verbatim}')
    return '\n'.join(out)

# ---------- generated table .tex ----------
def esc(s):
    s = (s.replace('\\', '\\textbackslash{}').replace('&', '\\&').replace('%', '\\%')
          .replace('_', '\\_').replace('#', '\\#').replace('~', '\\textasciitilde{}')
          .replace('^', '\\textasciicircum{}').replace('$', '\\$'))
    s = spell(uni(s))
    # TeX never breaks a line at '/' or '+' (only at hyphens and spaces), so a dense
    # table cell like "OPT/LLaMA/Qwen/DS" or "W+A+KV+sparsify" is one unbreakable token
    # that overflows its p{} column regardless of width. \allowbreak{} here must run last,
    # after the backslash-escaping above, or its own backslash gets double-escaped.
    s = s.replace('/', '/\\allowbreak{}').replace('+', '+\\allowbreak{}')
    # Citation-key remainders like "DoubleBinaryFactorization" (after the one hyphen in
    # "Anon2025-DoubleBinaryFactorization") are camelCase with no further break point;
    # allow a break at each lowercase/digit -> uppercase boundary.
    return re.sub(r'(?<=[a-z0-9])(?=[A-Z])', r'\\allowbreak{}', s)

def csv_longtable(path, caption, label, cols, colspec, headers, landscape=False, cite_col=None, flag=None):
    # `headers` are plain-word display labels (never the raw snake_case CSV column
    # names - those are code/data-schema identifiers, not paper prose, and LaTeX also
    # cannot break a bare "weight_repr" onto a second line, which overflows a narrow
    # header cell into its neighbour). `landscape` wraps the table in landscape.sty so
    # wide multi-column data tables get the ~24cm of a4-landscape width instead of ~16cm
    # portrait; both are needed for a 8-9 column table at footnotesize.
    # `cite_col` names a column (must match an inventory id / bib key) whose cell is
    # emitted as \citet{...} rather than escaped text, so every enumerated corpus row is
    # traceable to the numbered bibliography and the reference list stays complete.
    rows = list(csv.reader(open(path, encoding='utf-8')))
    hdr = rows[0]
    idx = [hdr.index(c) for c in cols]
    cite_i = hdr.index(cite_col) if cite_col else None
    def cell(row, i):
        if i >= len(row):
            return ''
        if i == cite_i and row[i].strip():
            return r'\citet{%s}' % row[i].strip()
        out = esc(row[i])
        # `flag` = (shown column, basis column): dagger when the basis says 'effective'
        if flag and i == hdr.index(flag[0]) and row[hdr.index(flag[1])].startswith('effective'):
            out += r'\rlap{$^{\dagger}$}'
        return out
    # Keep columns justified (ragged-right p{} cells cannot compress a slightly-long line
    # and then protrude by a point or two). \hbadness=10000 silences the underfull-hbox
    # report that a one-word cell in a wide fixed column otherwise raises hundreds of
    # times; \hfuzz absorbs sub-point rounding; \emergencystretch lets dense cells relax.
    L = []
    if landscape:
        L.append(r'\begin{landscape}')
    L += [r'\begingroup\footnotesize\setlength{\tabcolsep}{4pt}'
          r'\hbadness=10000 \hfuzz=2pt \emergencystretch=3em',
         r'\begin{longtable}{%s}' % colspec,
         r'\caption{%s}\label{%s}\\' % (caption, label),
         r'\toprule ' + ' & '.join(headers) + r' \\ \midrule \endfirsthead',
         r'\toprule ' + ' & '.join(headers) + r' \\ \midrule \endhead',
         r'\bottomrule \endfoot']
    for row in rows[1:]:
        L.append(' & '.join(cell(row, i) for i in idx) + r' \\')
    L += [r'\end{longtable}', r'\endgroup']
    if landscape:
        L.append(r'\end{landscape}')
    return '\n'.join(L)

os.makedirs('tables', exist_ok=True)
T1 = csv_longtable(
 'data/inventory.csv',
 'Classification of the surveyed corpus on the taxonomy axes. '
 'Weight type, training paradigm, and quantized components each partition the '
 'corpus; their counts sum to 150. \\emph{Evidence basis} gives venue (\\emph{preprint} if '
 'not peer reviewed) and independent-check status (\\emph{ext.\\ repro} for an external '
 'one); it is not a graded score. In the cells: \\emph{n/a} = axis does not apply; '
 '\\emph{NA} = not applicable (activation-bit/systems-layer); \\emph{NR} = not reported; '
 '\\emph{var} = a range rather than one value.',
 'tab:classification',
 ['id', 'year', 'weight_repr', 'paradigm', 'components', 'act_bits', 'systems_layers', 'modality', 'basis'],
 r'p{3.2cm} p{1cm} p{1.9cm} p{2.2cm} p{2.2cm} p{1.3cm} p{2.2cm} p{2.1cm} p{2.5cm}',
 ['Reference', 'Year', 'Weight type', 'Training paradigm', 'Components quantized', 'Act. bits', 'Systems layer', 'Modality', 'Evidence basis'],
 landscape=True, cite_col='id')
T5 = csv_longtable(
 'data/results.csv',
 'Reported headline results (author-reported; a subset is independently re-measured '
 'elsewhere in this paper). '
 '\\emph{Nominal} is the code width the method targets, with \\emph{var} for a range; '
 '\\emph{stored} is bits per quantized weight including scales, masks or index overhead, '
 'and is blank where no source accounting gives it (Section~8.6). Only like columns are '
 'comparable. '
 '\\emph{Evidence basis} '
 'is venue plus independent-check status; it is not a graded score. '
 'Blank cells mean not reported.',
 'tab:results',
 ['id', 'model', 'scale', 'config', 'nominal_bits', 'stored_bits', 'ppl_wikitext2', 'zeroshot_avg', 'mem', 'latency_or_speed', 'basis'],
 r'p{2.3cm} p{1.8cm} p{1.1cm} p{2.5cm} p{1.2cm} p{1.0cm} p{1.8cm} p{2.5cm} p{1.2cm} p{2.15cm} p{1.95cm}',
 ['Reference', 'Model', 'Scale', 'Configuration', 'Nominal bits', 'Stored bits', 'WikiText-2 ppl.', 'Zero-shot avg.', 'Memory', 'Latency / speed', 'Evidence basis'],
 landscape=True, cite_col='id')
# also emitted as standalone files for optional \input use; the main .tex inlines them (see AFTER) so it stays self-contained
open('tables/table1.tex', 'w', encoding='utf-8').write(T1)
open('tables/table5.tex', 'w', encoding='utf-8').write(T5)
print('tables written')

# ---------- pre-rendered native TikZ/pgfplots figures ----------
# Every pgfplots axis/bar/scatter figure below is written out here as a standalone .tex
# source (still recomputed from data/*.csv on every run, so nothing drifts from the
# corpus) and compiled separately to a PDF that the main document just \includegraphics's.
# This is what actually fixes slow/failing compiles on resource-limited services like
# Overleaf's free tier: pgfplots' per-figure coordinate and tick computation is the
# single biggest cost in compiling this document, and moving it out means the main
# document no longer loads pgfplots (or tikz) at all. The `geometry` line here must stay
# byte-identical to the main preamble's: it is what makes a pgfplots `width=0.6\textwidth`
# option resolve to the exact same absolute size here as it would embedded in the main
# document, even though `standalone` crops the final page to the content's bounding box.
_STANDALONE_GEOMETRY = r"\usepackage[a4paper,margin=0.85in]{geometry}"
def _standalone_tex(body, groupplots=False):
    pgf = ("\\usepackage{pgfplots}\n\\pgfplotsset{compat=1.16}\n"
           + ("\\usepgfplotslibrary{groupplots}\n" if groupplots else ''))
    return (r"""\documentclass[11pt,tikz,border={14pt 14pt 14pt 14pt}]{standalone}
""" + _STANDALONE_GEOMETRY + "\n" + r"""\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb}
""" + pgf + r"""\begin{document}
""" + body + r"""
\end{document}
""")
def write_standalone_fig(slug, body, groupplots=False):
    open(f'figures/fig-{slug}.tex', 'w', encoding='utf-8').write(_standalone_tex(body, groupplots))

# figure floats: plain \begin{figure}...\end{figure} blocks, one per figure asset in
# figures/ (found via \graphicspath in the preamble). No placeholder fallback: if a PDF
# is missing the build fails loudly at compile time rather than silently, which is the
# point once the figures are meant to be final rather than in-progress.
FIG1 = (r"""
\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{fig1-taxonomy.pdf}
\caption{Five-axis taxonomy of the surveyed corpus (150 works, listed in Table 1). Axes 1, 2, 3 and 5 partition the corpus; axis 4 is a non-exclusive tally. Light grey marks works to which an axis does not apply.}
\label{fig:taxonomy}
\end{figure}
""")
FIGORG = (r"""
\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{fig-roadmap.pdf}
\caption{Organization of the paper as a tree, read in two columns left to right. The shaded branches are this paper's analytical contribution.}
\label{fig:roadmap}
\end{figure}
""")
FIG3 = (r"""
\begin{figure}[htbp]
\centering
\includegraphics[width=0.82\textwidth]{fig3-timeline.pdf}
\caption{Milestones in native 1-bit and 1.58-bit LLM research, January 2023 to June 2026, in order of first arXiv posting. Colors distinguish training and scaling work, post-training quantization, and kernels or hardware. The selection is curated, not the full corpus; the full classification is Table 1.}
\label{fig:timeline}
\end{figure}
""")
FIG4 = (r"""
\begin{figure}[htbp]
\centering
\includegraphics[width=\textwidth]{fig-datapath.pdf}
\caption{Three \texttt{BitLinear} variants with ternary weights: (a) INT8 activations; (b) INT4 activations after a Hadamard transform; (c) INT4 for most inputs and INT8 for the two sparse intermediate states.}
\label{fig:datapath}
\end{figure}
""")

# Fig: native pgfplots. The efficiency re-evaluation - BitNet i2_s vs Qwen2.5-1.5B at
# three quantisation levels, four threads, from Section 10.4 (Table in draft/09).
# BitNet in the accent colour; the Qwen baselines in a graded blue.
_body_efficiency_bars = r"""
\definecolor{bnAccent}{HTML}{D95F0E}
\definecolor{bn8Accent}{HTML}{FDAE6B}
\definecolor{q4Blue}{HTML}{2166AC}
\definecolor{q8Blue}{HTML}{6BAED6}
\definecolor{f16Blue}{HTML}{C6DBEF}
\begin{tikzpicture}
\begin{groupplot}[
  group style={group size=2 by 2, horizontal sep=1.5cm, vertical sep=1.4cm},
  width=0.46\textwidth, height=4.8cm,
  ybar=0pt, /pgf/bar shift=0pt, enlarge x limits=0.16,
  symbolic x coords={BN,BN8,Q4,Q8,F16}, xtick={BN,BN8,Q4,Q8,F16},
  xticklabel style={font=\scriptsize}, yticklabel style={font=\scriptsize},
  title style={font=\small}, ymin=0, ymajorgrids, tick align=inside,
  every axis plot/.append style={draw=black!45, bar width=11pt},
]
\nextgroupplot[title={decode tok/s, 8 threads}, ymax=75]
  \addplot[fill=bnAccent] coordinates {(BN,50.4)};
  \addplot[fill=bn8Accent] coordinates {(BN8,65.8)};
  \addplot[fill=q4Blue] coordinates {(Q4,54.1)};
  \addplot[fill=q8Blue] coordinates {(Q8,43.1)};
  \addplot[fill=f16Blue] coordinates {(F16,23.1)};
  \draw[black, line width=0.7pt] (axis cs:BN,46.8) -- (axis cs:BN,53.1);
  \draw[black, line width=0.7pt] (axis cs:BN8,65.1) -- (axis cs:BN8,68.0);
  \draw[black, line width=0.7pt] (axis cs:Q4,51.7) -- (axis cs:Q4,57.3);
  \draw[black, line width=0.7pt] (axis cs:Q8,38.0) -- (axis cs:Q8,44.2);
  \draw[black, line width=0.7pt] (axis cs:F16,21.3) -- (axis cs:F16,23.9);
\nextgroupplot[title={file size (GiB)}, ymax=3.7]
  \addplot[fill=bnAccent] coordinates {(BN,1.11)};
  \addplot[fill=bn8Accent] coordinates {(BN8,0.82)};
  \addplot[fill=q4Blue] coordinates {(Q4,1.04)};
  \addplot[fill=q8Blue] coordinates {(Q8,1.76)};
  \addplot[fill=f16Blue] coordinates {(F16,3.32)};
\nextgroupplot[title={peak working set, mapped (GiB)}, ymax=3.7]
  \addplot[fill=bnAccent] coordinates {(BN,1.19)};
  \addplot[fill=bn8Accent] coordinates {(BN8,0.90)};
  \addplot[fill=q4Blue] coordinates {(Q4,1.57)};
  \addplot[fill=q8Blue] coordinates {(Q8,1.60)};
  \addplot[fill=f16Blue] coordinates {(F16,2.95)};
\nextgroupplot[title={peak working set, not mapped (GiB)}, ymax=3.7]
  \addplot[fill=bnAccent] coordinates {(BN,1.19)};
  \addplot[fill=bn8Accent] coordinates {(BN8,0.90)};
  \addplot[fill=q4Blue] coordinates {(Q4,1.11)};
  \addplot[fill=q8Blue] coordinates {(Q8,1.83)};
  \addplot[fill=f16Blue] coordinates {(F16,3.38)};
\end{groupplot}
\end{tikzpicture}"""
write_standalone_fig('efficiency-bars', _body_efficiency_bars, groupplots=True)

FIG5 = (r"""
\begin{figure}[htbp]
\centering
\includegraphics{fig-efficiency-bars.pdf}
\caption{Efficiency re-evaluation on one x86 laptop: decode throughput at eight threads under controlled placement (median of five rounds; bars show the range), file size, and peak working set with and without memory-mapped loading. BN is the released BitNet b1.58 2B4T \texttt{I2\_S} file and BN8 our variant with an 8-bit embedding; Q4, Q8, and F16 are Qwen2.5-1.5B-Instruct at \texttt{Q4\_K\_M}, \texttt{Q8\_0}, and FP16.}
\label{fig:efficiency}
\end{figure}
""")

# Fig: native pgfplots. In-window corpus by year, stacked by evidence basis (Section 3.3),
# computed directly from data/inventory.csv so it never drifts from Table 1 / the
_gy = {}
for _r in inv.values():
    _y = _r['year'].strip()
    if _y.isdigit() and int(_y) >= 2023:
        _c = _gy.setdefault(_y, [0, 0])
        _c[0 if _r['corroborated'].strip() == 'yes' else 1] += 1
_gmax = max(a + b for a, b in _gy.values())
_gu = 5.2 / _gmax                      # cm per work
_gl = []
for _i, _y in enumerate(sorted(_gy)):
    _yes, _no = _gy[_y]
    _x = 1.1 + _i * 3.0
    _h1, _h2 = _yes * _gu, (_yes + _no) * _gu
    _gl.append(r'\fill[gcor] (%.2f,0) rectangle (%.2f,%.3f);' % (_x, _x + 1.7, _h1))
    if _no:
        _gl.append(r'\fill[gpre] (%.2f,%.3f) rectangle (%.2f,%.3f);' % (_x, _h1 + 0.03, _x + 1.7, _h2 + 0.03))
    for _n, _mid, _col in [(_yes, _h1 / 2, 'white'), (_no, (_h1 + _h2) / 2 + 0.03, 'black')]:
        if _n * _gu > 0.32:
            _gl.append(r'\node[text=%s] at (%.2f,%.3f) {%d};' % (_col, _x + 0.85, _mid, _n))
    _gl.append(r'\node[font=\small\bfseries, anchor=south] at (%.2f,%.3f) {%d};' % (_x + 0.85, _h2 + 0.05, _yes + _no))
    _name = _y + (r' \textnormal{\scriptsize (Jan--Jun)}' if _y == '2026' else '')
    _gl.append(r'\node[font=\small\bfseries, anchor=north] at (%.2f,-0.12) {%s};' % (_x + 0.85, _name))
    _gl.append(r'\node[text=gcor, anchor=north] at (%.2f,-0.68) {%d\%%};' % (_x + 0.85, round(100 * _yes / (_yes + _no))))
_body_growth = r"""
\definecolor{gcor}{HTML}{2F5F8F}
\definecolor{gpre}{HTML}{C9D6E3}
\begin{tikzpicture}[x=1cm, y=1cm, font=\footnotesize]
""" + '\n'.join(_gl) + r"""
\draw[black!70, line width=0.6pt] (0.8,0) -- (12.2,0);
\node[anchor=north east, text=gcor] at (0.95,-0.68) {corroborated};
\fill[gcor] (1.1,6.25) rectangle (1.42,6.0);
\node[anchor=west] at (1.5,6.12) {corroborated};
\fill[gpre] (1.1,5.75) rectangle (1.42,5.5);
\node[anchor=west] at (1.5,5.62) {single preprint};
\end{tikzpicture}"""
write_standalone_fig('growth', _body_growth)
FIGGROWTH = (r"""
\begin{figure}[htbp]
\centering
\includegraphics{fig-growth.pdf}
\caption{Works per year of first publication. Corroborated means peer reviewed or independently checked; recent years are partly waiting for review.}
\label{fig:growth}
\end{figure}
""")

_FIGHEAD = r"""
\definecolor{fblue}{HTML}{2F5F8F}
\definecolor{forange}{HTML}{B5651D}
\definecolor{fpale}{HTML}{C9D6E3}
\begin{tikzpicture}[x=1cm, y=1cm, font=\footnotesize]
"""


def _tikz(name, lines):
    write_standalone_fig(name, _FIGHEAD + '\n'.join(lines) + '\n' + r'\end{tikzpicture}')


def _float(var_pdf, label, caption):
    return ('\n\\begin{figure}[htbp]\n\\centering\n\\includegraphics{%s.pdf}\n\\caption{%s}\n\\label{%s}\n'
            '\\end{figure}\n' % (var_pdf, caption, label))


# Fig: weight representation x training paradigm, with row and column totals.
_hp = [('native-scratch', 'Native'), ('continual-QAT', 'Continual'), ('QAT-finetune', 'Fine-tuning'),
       ('PTQ', 'Post-training')]
_hw = [('ternary', 'Ternary'), ('binary', 'Binary'), ('mixed-partial', 'Mixed')]
_hc = {(w, p): 0 for w, _ in _hw for p, _ in _hp}
for _r in inv.values():
    _k = (_r['weight_repr'].strip(), _r['paradigm'].strip())
    if _k in _hc:
        _hc[_k] += 1
_hm = max(_hc.values())
_L = []
for _j, (_p, _pn) in enumerate(_hp):
    _L.append(r'\node[font=\footnotesize\bfseries] at (%.2f,0.35) {%s};' % (1.25 + 2.4 * _j, _pn))
    _L.append(r'\node[text=black!60] at (%.2f,-3.55) {%d};' % (1.25 + 2.4 * _j, sum(_hc[w, _p] for w, _ in _hw)))
for _i, (_w, _wn) in enumerate(_hw):
    _y = -0.55 - 1.0 * _i
    _L.append(r'\node[anchor=east, font=\footnotesize\bfseries] at (-0.1,%.2f) {%s};' % (_y, _wn))
    for _j, (_p, _pn) in enumerate(_hp):
        _v = _hc[_w, _p]
        _pct = 6 + round(94 * _v / _hm)
        _x = 0.1 + 2.4 * _j
        _L.append(r'\fill[fblue!%d] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (_pct, _x, _y - 0.46, _x + 2.3, _y + 0.46))
        _L.append(r'\node[font=\small, text=%s] at (%.2f,%.2f) {%d};' % ('white' if _pct > 50 else 'black', _x + 1.15, _y, _v))
    _L.append(r'\node[text=black!60] at (10.15,%.2f) {%d};' % (_y, sum(_hc[_w, p] for p, _ in _hp)))
_L.append(r'\node[text=black!60] at (10.15,0.35) {total};')
_L.append(r'\node[anchor=east, text=black!60] at (-0.1,-3.55) {total};')
_tikz('heatmap', _L)
FIGHEATMAP = _float('fig-heatmap', 'fig:heatmap',
    'Weight type against training paradigm, for the works that have both. Native training is mostly ternary; '
    'post-training quantization is mostly binary or mixed.')


# Fig: nominal against stored bits per quantized weight (the figures of Table tab:results).
_rows = [('STBLLM', None, 4.13), ('BiLLM', 1.08, 2.88), ('ARB-LLM', 1.08, 2.51), ('ICQuant', 2.0, 2.3),
         ('RaBiT', 2.0, 2.02), (r'Ternary, I2\_S', 1.58, 2.0), ('PTQ1.61', 1.60, 1.61), (r'Ternary, TQ1', 1.58, 1.6)]
_X = lambda b: (b - 0.8) * 3.1
_L = []
for _t in [1, 2, 3, 4]:
    _L.append(r'\draw[black!12] (%.2f,0.4) -- (%.2f,%.2f);' % (_X(_t), _X(_t), -0.6 * len(_rows) + 0.3))
    _L.append(r'\node[text=black!60] at (%.2f,%.2f) {%d};' % (_X(_t), -0.6 * len(_rows), _t))
_L.append(r'\node at (%.2f,%.2f) {bits per quantized weight};' % (_X(2.5), -0.6 * len(_rows) - 0.45))
for _i, (_n, _nom, _sto) in enumerate(_rows):
    _y = -0.6 * _i
    _L.append(r'\node[anchor=east] at (-0.2,%.2f) {%s};' % (_y, _n))
    if _nom is None:
        _L.append(r'\draw[forange!70, line width=2pt, densely dotted] (%.2f,%.2f) -- (%.2f,%.2f);' % (_X(0.85), _y, _X(_sto), _y))
        _label = r'${<}1 \rightarrow$ %.2f' % _sto
    else:
        _L.append(r'\draw[forange!70, line width=2pt] (%.2f,%.2f) -- (%.2f,%.2f);' % (_X(_nom), _y, _X(_sto), _y))
        _L.append(r'\draw[forange, line width=1pt, fill=white] (%.2f,%.2f) circle (0.11);' % (_X(_nom), _y))
        _label = r'%.2f $\rightarrow$ %.2f' % (_nom, _sto)
    _L.append(r'\fill[forange] (%.2f,%.2f) circle (0.12);' % (_X(_sto), _y))
    _L.append(r'\node[anchor=west, text=black!70] at (%.2f,%.2f) {%s};' % (11.0, _y, _label))
_L.append(r'\draw[forange, line width=1pt, fill=white] (0.2,0.85) circle (0.11);')
_L.append(r'\node[anchor=west] at (0.4,0.85) {nominal};')
_L.append(r'\fill[forange] (2.4,0.85) circle (0.12);')
_L.append(r'\node[anchor=west] at (2.6,0.85) {stored, with overhead};')
_tikz('effbits', _L)
FIGBITS = _float('fig-effbits', 'fig:effbits',
    r'Nominal against stored bits per quantized weight. STBLLM, BiLLM and ARB-LLM follow the NanoQuant '
    r'accounting \cite{Chong2026-NanoQuant}; the other method figures are their authors\textquotesingle{}.')


# Fig: native pgfplots. Paired differences from FP16 in the seven-task mean for the matched
# Spectra models (Table tab:acc-controlled), by model size, with 95% bootstrap intervals.
_body_controlledpairs = r"""
\definecolor{ctrlOrange}{HTML}{D95F0E}
\definecolor{ctrlBlue}{HTML}{2166AC}
\begin{tikzpicture}
\begin{axis}[
  width=0.85\textwidth, height=6cm,
  xlabel={model size (billion parameters)}, xlabel style={font=\small},
  ylabel={difference from FP16 (points)}, ylabel style={font=\small},
  xmin=0.5, xmax=4.5, xtick={1,2,3,4}, xticklabels={1.1,1.5,2.4,3.9},
  ymin=-5, ymax=1.5, ymajorgrids, grid style={draw=black!10},
  tick label style={font=\small}, axis line style={draw=black!45}, tick align=outside,
  legend style={font=\scriptsize, at={(0.98,0.04)}, anchor=south east, draw=black!30},
  legend cell align=left,
]
\fill[black!8] (axis cs:0.5,-1) rectangle (axis cs:4.5,1);
\draw[black!50] (axis cs:0.5,0) -- (axis cs:4.5,0);
\addplot[only marks, mark=*, mark size=2.5pt, color=ctrlOrange,
  error bars/.cd, y dir=both, y explicit]
  coordinates {(0.93,-3.15) +- (0,0.81) (1.93,-3.70) +- (0,0.82) (2.93,-1.84) +- (0,0.80) (3.93,-0.60) +- (0,0.76)};
\addlegendentry{ternary (TriLM) minus FP16}
\addplot[only marks, mark=square*, mark size=2.3pt, color=ctrlBlue,
  error bars/.cd, y dir=both, y explicit]
  coordinates {(1.07,-0.61) +- (0,0.54) (2.07,-0.59) +- (0,0.50) (3.07,-0.74) +- (0,0.50) (4.07,-0.32) +- (0,0.47)};
\addlegendentry{GPTQ 4-bit (QuantLM) minus FP16}
\end{axis}
\end{tikzpicture}"""
write_standalone_fig('controlledpairs', _body_controlledpairs)
FIGDUMBBELL = (r"""
\begin{figure}[htbp]
\centering
\includegraphics{fig-controlledpairs.pdf}
\caption{Matched Spectra models: difference from FP16 in the seven-task zero-shot mean (primary score) at four sizes, with 95\% paired bootstrap intervals over test items. The shaded band is the $\pm 1$-point margin. The parity reading in Table~\ref{tab:acc-controlled} uses the narrower 90\% intervals. Each point is one trained model.}
\label{fig:controlledpairs}
\end{figure}
""")

# Fig: plain TikZ, no data (didactic). The straight-through estimator (Section 2.3 / 6.3):
# the quantizer used in the forward pass and the clipped-identity gradient substituted for
# its true (almost-everywhere-zero) gradient in the backward pass.
_body_ste = r"""
\definecolor{stepos}{HTML}{2F5F8F}
\definecolor{steneg}{HTML}{B5651D}
\begin{tikzpicture}[x=1cm, y=1cm, font=\footnotesize,
  box/.style={draw=black!45, rounded corners=2pt, align=center, minimum height=1.05cm, inner sep=3pt},
  fwd/.style={->, line width=1pt, stepos},
  bwd/.style={->, line width=1pt, steneg, dashed}]
% ---- (a) one training step ----
\node[anchor=west, font=\small\bfseries] at (0,6.35) {(a) One training step};
\node[box, text width=2.6cm] (w) at (1.45,4.9) {latent weight $w$\\{\scriptsize full precision}};
\node[box, text width=2.4cm, fill=black!7] (q) at (6.0,4.9) {quantizer $q$\\{\scriptsize rounds}};
\node[box, text width=2.4cm] (t) at (10.0,4.9) {$q(w)$\\{\scriptsize $-1$, $0$ or $+1$}};
\node[box, text width=1.7cm] (l) at (13.55,4.9) {layer\\and loss $L$};
\draw[fwd] (w) -- (q);
\draw[fwd] (q) -- (t);
\draw[fwd] (t) -- (l);
\draw[bwd] (l.south) -- (13.55,3.55) -- (1.45,3.55) -- (w.south);
\node[fill=white, text=steneg, inner sep=2pt] at (6.0,3.55) {gradient passes straight through $q$};
\node[text=stepos, font=\scriptsize] at (3.75,5.17) {forward};
% ---- (b) forward ----
\begin{scope}[shift={(3.3,0.35)}]
\node[anchor=west, font=\small\bfseries] at (-3.3,2.35) {(b) Forward: rounding};
\fill[black!6] (-0.7,-1.5) rectangle (0.7,1.5);
\draw[->, black!60] (-2.5,0) -- (2.6,0) node[right] {$w$};
\draw[->, black!60] (0,-1.7) -- (0,1.75);
\draw[densely dashed, black!45] (-1.5,-1.5) -- (1.5,1.5);
\draw[line width=1.8pt, steneg] (-2.3,-1.4) -- (-0.7,-1.4);
\draw[line width=1.8pt, black!55] (-0.7,0) -- (0.7,0);
\draw[line width=1.8pt, stepos] (0.7,1.4) -- (2.3,1.4);
\foreach \x in {-0.7,0.7} {\draw[black!60] (\x,0.07) -- (\x,-0.07);}
\node[font=\scriptsize] at (-0.72,0.28) {$-0.5$};
\node[font=\scriptsize] at (0.72,-0.28) {$0.5$};
\node[text=steneg] at (-1.75,-1.7) {$-1$};
\node[text=stepos] at (1.9,1.7) {$+1$};
\node[font=\scriptsize, text=black!55, anchor=west] at (1.05,0.62) {identity};
\end{scope}
% ---- (c) backward ----
\begin{scope}[shift={(11.0,0.35)}]
\node[anchor=west, font=\small\bfseries] at (-3.0,2.35) {(c) Backward: the substitute};
\fill[steneg!12] (-1.4,0) rectangle (1.4,1.4);
\draw[->, black!60] (-2.5,0) -- (2.6,0) node[right] {$w$};
\draw[->, black!60] (0,-0.35) -- (0,1.85);
\draw[line width=1.8pt, steneg] (-2.3,0) -- (-1.4,0) -- (-1.4,1.4) -- (1.4,1.4) -- (1.4,0) -- (2.3,0);
\foreach \x in {-0.7,0.7} {\draw[->, line width=0.9pt, black!55] (\x,0) -- (\x,0.8);}
\node[font=\scriptsize, text=steneg, anchor=west] at (0.1,1.65) {used: 1};
\node[font=\scriptsize, text=black!60, align=center] at (0,-1.05)
  {true derivative of $q$: zero,\\except spikes at $\pm 0.5$};
\node[font=\scriptsize] at (-1.4,-0.28) {$-1$};
\node[font=\scriptsize] at (1.4,-0.28) {$1$};
\end{scope}
\end{tikzpicture}"""
write_standalone_fig('ste', _body_ste)
FIGSTE = (r"""
\begin{figure}[htbp]
\centering
\includegraphics{fig-ste.pdf}
\caption{The straight-through estimator. The forward pass rounds the latent weight to three values; the backward pass treats that rounding as the identity within a clipping range, so the latent weight can still be updated.}
\label{fig:ste}
\end{figure}
""")

# Fig: share of weight representations by year, one horizontal 100% bar per year.
_wk = [('ternary', 'Ternary', 'fblue', 'white'), ('binary', 'Binary', 'forange', 'white'),
       ('mixed-partial', 'Mixed', 'fpale', 'black'), ('n/a', 'No weight format', 'black!12', 'black!70')]
_wy = {}
for _r in inv.values():
    _y = _r['year'].strip()
    if _y.isdigit() and int(_y) >= 2023:
        _wy.setdefault(_y, {k[0]: 0 for k in _wk})[_r['weight_repr'].strip() or 'n/a'] += 1
_L = []
for _i, _y in enumerate(sorted(_wy)):
    _n = sum(_wy[_y].values())
    _yy = -0.85 * _i
    _L.append(r'\node[anchor=east, font=\footnotesize\bfseries] at (-0.15,%.2f) {%s};' % (_yy, _y))
    _x = 0.0
    for _key, _name, _col, _ink in _wk:
        _w = 11.0 * _wy[_y][_key] / _n
        if not _w:
            continue
        _L.append(r'\fill[%s] (%.3f,%.2f) rectangle (%.3f,%.2f);' % (_col, _x, _yy - 0.31, _x + _w, _yy + 0.31))
        if _w > 0.75:
            _L.append(r'\node[text=%s] at (%.3f,%.2f) {%d\%%};' % (_ink, _x + _w / 2, _yy, round(100 * _wy[_y][_key] / _n)))
        _x += _w
    _L.append(r'\node[anchor=west, text=black!60] at (11.15,%.2f) {%d works};' % (_yy, _n))
_x = 0.0
for _key, _name, _col, _ink in _wk:
    _L.append(r'\fill[%s] (%.2f,0.6) rectangle (%.2f,0.85);' % (_col, _x, _x + 0.3))
    _L.append(r'\node[anchor=west] at (%.2f,0.72) {%s};' % (_x + 0.36, _name))
    _x += 2.5
_tikz('weightyear', _L)
FIGWEIGHTYEAR = _float('fig-weightyear', 'fig:weightyear',
    'Weight types by year of first publication. The 2023 bar rests on four works, and 2026 covers January to June.')


# Fig: which layers of the stack each work contributes to, one ranked bar per combination.
_sl = {}
for _r in inv.values():
    _k = _r['systems_layers'].strip()
    _sl[_k] = _sl.get(_k, 0) + 1
_combos = [('algorithm', (1, 0, 0)), ('hardware', (0, 0, 1)), ('algo+kernel', (1, 1, 0)), ('kernel', (0, 1, 0)),
           ('algo+kernel+hw', (1, 1, 1)), ('kernel+hw', (0, 1, 1))]
_combos.sort(key=lambda c: -_sl.get(c[0], 0))
_top = max(_sl.get(c, 0) for c, _ in _combos)
_L = []
for _j, _n in enumerate(['Algorithm', 'Kernel', 'Hardware']):
    _L.append(r'\node[anchor=base west, rotate=65, font=\footnotesize\bfseries] at (%.2f,0.35) {%s};' % (0.62 * _j - 0.1, _n))
for _i, (_c, _on) in enumerate(_combos):
    _y = -0.62 * _i
    _on_x = [0.62 * _j for _j, v in enumerate(_on) if v]
    if len(_on_x) > 1:
        _L.append(r'\draw[fblue, line width=1.2pt] (%.2f,%.2f) -- (%.2f,%.2f);' % (_on_x[0], _y, _on_x[-1], _y))
    for _j, _v in enumerate(_on):
        _L.append(r'\fill[%s] (%.2f,%.2f) circle (0.14);' % ('fblue' if _v else 'black!13', 0.62 * _j, _y))
    _w = 8.8 * _sl.get(_c, 0) / _top
    _L.append(r'\fill[fblue] (2.1,%.2f) rectangle (%.2f,%.2f);' % (_y - 0.2, 2.1 + _w, _y + 0.2))
    _L.append(r'\node[anchor=west] at (%.2f,%.2f) {%d};' % (2.18 + _w, _y, _sl.get(_c, 0)))
_L.append(r'\node[anchor=base west, font=\footnotesize\bfseries] at (2.1,0.35) {Works};')
_tikz('systemsvenn', _L)
FIGVENN = _float('fig-systemsvenn', 'fig:systemsvenn',
    'Layers of the stack that each work contributes to. Only %d works span all three; %d surveys with no systems '
    'contribution are not shown.' % (_sl.get('algo+kernel+hw', 0), _sl.get('NA', 0)))


ORDER = ['01-introduction', '02-background', '03-methodology', '04-taxonomy', '05-architecture',
         '06-training', '07-systems', '07b-benchmarking', '08-applications', '09-reproduction',
         '10-open-problems', '11-conclusion']
AFTER = {
 '01-introduction': '\n' + FIGORG + '\n' + FIG3 + '\n',
 '02-background': '\n' + FIGSTE + '\n',
 '03-methodology': '\n' + FIGGROWTH + '\n',
 '04-taxonomy': '\n' + FIG1 + '\n' + FIGHEATMAP + '\n' + FIGWEIGHTYEAR + '\n' + T1 + '\n',
 '05-architecture': '\n' + FIG4 + '\n',
 '07-systems': '\n' + FIGVENN + '\n',
 '07b-benchmarking': '\n\n' + T5 + '\n' + FIGBITS + '\n',
 '09-reproduction': '\n' + FIG5 + '\n',
}
# Full authorship lives only in a local, gitignored override file (local/authors_full.tex)
# so the tracked script and the public repo never carry the co-author's name pre-publication;
# absent that file (e.g. on a fresh clone from GitHub) the build falls back to a single-name
# attribution. The override file's first line is "% PDF_AUTHOR: <name>", the rest is the
# \author/\affil LaTeX block.
_authors_override = 'local/authors_full.tex'
if os.path.exists(_authors_override):
    _marker, _rest = open(_authors_override, encoding='utf-8').read().split('\n', 1)
    PDF_AUTHOR = _marker.split(':', 1)[1].strip()
    AUTHOR_BLOCK = _rest.strip()
else:
    AUTHOR_BLOCK = (
        r"\author{Habib Ullah Manzoor et al.\thanks{Corresponding author. Email: \texttt{habib.manzoor@uws.ac.uk}}}"
        "\n" r"\affil{School of Computing, Engineering and Physical Sciences, University of the West of Scotland, UK}"
    )
    PDF_AUTHOR = 'Habib Ullah Manzoor et al.'

PREAMBLE = r"""\documentclass[11pt]{article}
\usepackage[a4paper,margin=0.85in]{geometry}
\usepackage[T1]{fontenc}
\usepackage{lmodern}
\usepackage{amsmath,amssymb,textcomp}
\usepackage{booktabs,longtable,array,tabularx}
\newcolumntype{L}{>{\raggedright\arraybackslash}X}
\usepackage{pdflscape}
\usepackage{graphicx}
\usepackage[numbers,sort&compress]{natbib}
\usepackage{xurl}
\usepackage{hyperref}
\hypersetup{
  colorlinks=true, linkcolor=black, citecolor=black, urlcolor=blue,
  pdftitle={Native 1-Bit and 1.58-Bit Large Language Models: A Survey and an Independent Re-Evaluation},
  pdfauthor={@@PDF_AUTHOR@@},
  pdfsubject={Survey and independent re-evaluation of native 1-bit and 1.58-bit large language models},
  pdfkeywords={1-bit language models, 1.58-bit language models, BitNet, quantization-aware training, efficient inference, hardware co-design}
}
\usepackage{microtype}
\usepackage{caption}
\usepackage{authblk}
\captionsetup{font=small,labelfont=bf,skip=4pt}
\graphicspath{{figures/}}
\setcounter{secnumdepth}{3}
\title{Native 1-Bit and 1.58-Bit Large Language Models:\\[2pt]
       A Survey and an Independent Re-Evaluation}
@@AUTHOR_BLOCK@@
\date{}
\begin{document}
\maketitle
\begin{abstract}
\noindent Large language models spend much of their computing effort on matrix
multiplication. This cost can be reduced by limiting the weights in the main layers to two values,
$\{-1,+1\}$ (binary), or three values, $\{-1,0,+1\}$ (ternary). Multiplication by these
weights then becomes simple addition and subtraction. We focus on native models, which are
trained with this limit from the start. We also cover methods that convert existing models
to between one and two bits per weight. This paper is a curated, open-access survey of 145 works from 2023 to 2026. It
organizes them in a taxonomy, separates nominal bit-width, stored bits, and whole-model
size, and re-evaluates accuracy and efficiency independently. We compare native ternary,
FP16, and GPTQ 4-bit models with matched parameter counts and training data at 1.1, 1.5,
2.4, and 3.9 billion parameters, using the mean of seven zero-shot tasks and a 1-point
margin that was fixed after the 2.4-billion results were known. The ternary model falls
short of FP16 by more than this margin at the three smaller sizes, by 3.2, 3.7, and 1.8
points. At 3.9 billion the 0.6-point difference is inconclusive, so parity is not shown at
any size. At 2.4 billion the answer depends on the metric: with plain accuracy the gap is
0.6 points. The 4-bit models, which use more bits per weight, trail FP16 by 0.3 to 0.7
points. With one run per model and four sizes, we cannot say how the gap changes with
scale. On one x86 laptop, the released file of the main open 1-bit model decoded 2.2 to
2.4 times as fast as a half-precision build of a smaller baseline model. It was no better
in decode speed or file size than three 4-bit builds of that baseline, and it used less
memory than they did only with memory-mapped loading. Storing only its 16-bit embedding in
8 bits gave a smaller file that used less memory, was at least as fast as those builds, and
was within 0.33 points of the released file's accuracy. Run through the same software, the
released file scored 3.9 points above the 4-bit k-quant file, although these are two
different models. The reference CPU runtime also needed a model-specific activation fix to
run this model correctly. How low activation precision can go, and whether training stays
stable at very large scales, remain open problems.
\end{abstract}

\noindent\textbf{Index Terms:} 1-bit and 1.58-bit language models, BitNet,
quantization-aware training, efficient inference, hardware co-design.
\medskip
"""
PREAMBLE = PREAMBLE.replace('@@PDF_AUTHOR@@', PDF_AUTHOR).replace('@@AUTHOR_BLOCK@@', AUTHOR_BLOCK)
body = []
for name in ORDER:
    tag = '07b' if name.startswith('07b') else name.split('-')[0]
    body.append('\n%% ===== ' + name + '\n' + convert_file(os.path.join('draft', name + '.md'), tag))
    if name in AFTER:
        body.append(AFTER[name])
FUNDING = (r"""

\section*{Funding}

The Researchers would like to thank the Deanship of Graduate Studies and Scientific
Research at Qassim University (\url{https://www.qu.edu.sa}) for financial support
(QU-APC-2026).
""")
CODE_AVAILABILITY = (r"""

\section*{Code and Data Availability}

The independent reproduction pipeline of Section~\ref{sec:repro}, including every run
script, the pinned environment files (harness and repository commits, Hugging Face
checkpoint revisions, and the one-line runtime fix of Section~10.3), and the raw
per-configuration logs behind every number reported in Section~10, is publicly available
at \href{https://github.com/habibullahmanzoor/1-Bit-Survey}{https://github.com/habibullahmanzoor/1-Bit-Survey}.
The same repository holds the 150-work taxonomy classification behind Table~1, the
headline-results data behind Table~2, and the scripts that assemble this manuscript from
its source. The 150 works classified in Table~1 are open-access (Section~3.1) but are
indexed there by title and source URL rather than redistributed, since open-access status
does not confer redistribution rights.
""")
DECLARATION = (r"""

\section*{Declaration of Generative AI and AI-Assisted Technologies in the Writing Process}

During the preparation of this work, the authors used Claude (Anthropic) to assist with
literature search support, drafting and editing manuscript text, generating figures from
author-specified content and data, and scripting the independent reproduction experiments
in Section~\ref{sec:repro}. The reported measurements were produced by running the cited
third-party software and released model checkpoints directly, not by the AI assistant.
All AI-assisted output was reviewed and verified by the authors, who take full
responsibility for the content and conclusions of this manuscript.
""")
TAIL = (FUNDING + CODE_AVAILABILITY + DECLARATION +
        '\n\n\\bibliographystyle{unsrtnat}  %% numbered in ascending order of first citation\n'
        '\\bibliography{references}\n\\end{document}\n')
doc = PREAMBLE + '\n'.join(body) + TAIL
# the matched-comparison figure sits with its discussion, ahead of the next subsection
_after_fig = r'\subsubsection{Less-controlled pairings}'
assert doc.count(_after_fig) == 1
doc = doc.replace(_after_fig, FIGDUMBBELL + '\n' + _after_fig)

def _wide_figure(name, label, caption):
    return ('\n\\begin{figure}[htbp]\n\\centering\n\\includegraphics[width=\\textwidth]{%s.pdf}\n'
            '\\caption{%s}\n\\label{%s}\n\\end{figure}\n' % (name, caption, label))


FIGFRAME = _wide_figure('fig-story', 'fig:framework',
    'Ternary weights from training to measurement, and the breadth of the surveyed work. Weight values '
    'in the grids are illustrative; sizes, speeds (decode, eight threads), scores (seven-task mean) and '
    'counts are those reported in this paper.')
FIGEVAL = _wide_figure('fig-evaldesign', 'fig:evaldesign',
    'Design of the re-evaluation. Matched Spectra models answer the accuracy question. The GGUF files that are '
    'timed are also measured for memory, and four of them are scored for accuracy, through one runtime. The '
    'less-controlled pairings of Section~10.3 are not shown.')
for _before, _fig in [(r'\subsection{Related surveys}', FIGFRAME), (r'\subsection{Accuracy results}', FIGEVAL)]:
    assert doc.count(_before) == 1, _before
    doc = doc.replace(_before, _fig + '\n' + _before)

# --- global tidy passes ---
# merge adjacent \cite commands that ended up split across a wrapped line
for _ in range(4):
    doc = re.sub(r'\\cite\{([^}]+)\}[ \t]*\n?[ \t]*\\cite\{([^}]+)\}', r'\\cite{\1,\2}', doc)
# pull a stray line-leading punctuation mark back onto the previous line (from deleted placeholders / wrapped cites)
doc = re.sub(r'\}\s*\n[ \t]*([,.;:])', r'}\1\n', doc)
doc = re.sub(r'(?<=\S)\s*\n[ \t]*([,.;:])\s', r'\1 ', doc)
# "Section (\S 3)" style leftovers -> "Section 3"
doc = doc.replace('Section (\\S\\ref', 'Section~\\ref').replace('(\\S\\ref{', '\\ref{')
doc = re.sub(r'Section\s+\(?\\ref\{', r'Section~\\ref{', doc)
# tidy space-before-punctuation and 3+ spaces introduced by substitutions
doc = re.sub(r' {3,}', ' ', doc)
doc = re.sub(r'(?<=\S) +([,.;:)])', r'\1', doc)
doc = doc.replace('(Section 9); .', '(Section 9).').replace('; .', '.')
# straight double quotes that spanned a line break (missed by the per-line pass)
doc = re.sub(r'"([^"\n]*(?:\n[^"\n]*)?)"', lambda m: "``" + m.group(1) + "''", doc)

open('1bit-llm-survey.tex', 'w', encoding='utf-8').write(doc)
print('1bit-llm-survey.tex:', os.path.getsize('1bit-llm-survey.tex'), 'bytes')
