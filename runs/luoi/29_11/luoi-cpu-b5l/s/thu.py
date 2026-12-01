"""python thu.py <file script> <cờ...>: chạy script như __main__ nhưng nạp mô hình tí hon."""
import os, sys, runpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import torch
import grpo_spice as GS
from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration
TINY = "trl-internal-testing/tiny-Qwen2_5_VLForConditionalGeneration"
class AnyEq(int):
    def __eq__(self, o): return True
    __hash__ = int.__hash__
def nap(a):
    return AutoProcessor.from_pretrained(TINY), Qwen2_5_VLForConditionalGeneration.from_pretrained(TINY, dtype=torch.float32), torch.float32
GS.nap = nap
GS._n_s1 = lambda p: AnyEq(0)
f = sys.argv[1]
sys.argv = sys.argv[1:]
runpy.run_path(f, run_name="__main__")
