p2 ar_grpo.py khớp md5 G1

== ar_ar_101: 125 dòng log, không đọc được 0, giá trị không hữu hạn 1 [(82, 'grad_norm')]
   KL cuối 0.0312 · TB20 0.0176 · max 0.0993 (bước 42); grad TB nan max 2.923; thưởng 50 đầu 0.528 50 cuối 0.542
   1 × [tiếp từ] /kaggle/working/ar_ar_101/checkpoint-275
   1 × [nạp default] 504 tensor · |lora_B| 0.0000 → 7.3078 · khoá lạ 0
   1 × [LoRA mới] tham số học 14,966,784 · S1 có 14,966,784
   1 × [câu nhắc] 1000 · bỏ {'nguon': 'train_v3.jsonl'} · n_char max 1422
   1 × [trọng số] tắt · tap 1.0000 · wait 1.0000 · scroll 2.1465 · open_app 2.7051 · input_text 3.0000 · navigate_back 3.0000 · số câu nhắc {'input_text': 49, 'navigate_back': 39, 'open_app': 85, 'scroll': 1
   1 × [chặn NaN] remove_invalid_values=True khi sinh
   Traceback/OOM/STOP: 0
   manifest khác MATCH G1: {'arm': ('MATCH', 'AR')}
   prompt_keys giống G1: True
   checkpoint-300: global_step 300, 1008 tensor, hỏng 0, |B| 0.5697, tệp 14
   checkpoint-375: global_step 375, 1008 tensor, hỏng 0, |B| 0.6318, tệp 14
   checkpoint-400: global_step 400, 1008 tensor, hỏng 0, |B| 0.6468, tệp 14

== ar_matchpb_101: 150 dòng log, không đọc được 0, giá trị không hữu hạn 0 []
   KL cuối 0.0115 · TB20 0.0098 · max 0.0349 (bước 120); grad TB 1.469 max 6.939; thưởng 50 đầu 0.450 50 cuối 0.483
   1 × [tiếp từ] /kaggle/working/ar_matchpb_101/checkpoint-250
   1 × [nạp default] 504 tensor · |lora_B| 0.0000 → 6.5324 · khoá lạ 0
   1 × [LoRA mới] tham số học 14,966,784 · S1 có 14,966,784
   1 × [câu nhắc] 1000 · bỏ {'nguon': 'train_v3.jsonl'} · n_char max 1422
   1 × [trọng số] BẬT · tap 1.0000 · wait 1.0000 · scroll 2.1465 · open_app 2.7051 · input_text 3.0000 · navigate_back 3.0000 · số câu nhắc {'input_text': 49, 'navigate_back': 39, 'open_app': 85, 'scroll': 1
   1 × [chặn NaN] remove_invalid_values=True khi sinh
   Traceback/OOM/STOP: 0
   manifest khác MATCH G1: {'arm': ('MATCH', 'MATCH+B'), 'can_bang': (False, True)}
   prompt_keys giống G1: True
   checkpoint-300: global_step 300, 1008 tensor, hỏng 0, |B| 0.5373, tệp 14
   checkpoint-375: global_step 375, 1008 tensor, hỏng 0, |B| 0.6014, tệp 14
   checkpoint-400: global_step 400, 1008 tensor, hỏng 0, |B| 0.6174, tệp 14
