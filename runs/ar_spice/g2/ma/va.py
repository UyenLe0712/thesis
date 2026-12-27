# -*- coding: utf-8 -*-
"""Dựng bản sao làm việc của hai builder G1. Mỗi chỗ thay phải khớp đúng một lần, không thì dừng. Không sửa tệp trong REPO."""
import hashlib, json, os, sys
R, H = os.path.abspath(sys.argv[1]), os.path.dirname(os.path.abspath(__file__))
SN = os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen2.5-VL-3B-Instruct/snapshots/66285546d2b821cf421d4f5eb2576359d3770cd3")
QW = json.load(open(f"{H}/qwen_sha.json")) if os.path.exists(f"{H}/qwen_sha.json") else {f: b if len(b := os.path.basename(os.readlink(f"{SN}/{f}"))) == 64 else hashlib.sha256(open(f"{SN}/{f}", "rb").read()).hexdigest() for f in sorted(os.listdir(SN))}   # tệp LFS: tên blob là SHA-256
json.dump(QW, open(f"{H}/qwen_sha.json", "w"), indent=1)
# hai tệp cấu hình của Kaggle Models khác bản Hugging Face (generation_config có top_k 1) nên nhúng bản cục bộ vào notebook
NHO = {f: open(f"{SN}/{f}", encoding="utf-8").read() for f in ("generation_config.json", "preprocessor_config.json")}
# cache HF giả lập trỏ vào Kaggle Models; HF_HUB_OFFLINE đặt trước mọi lệnh nạp model
OFF = f'''QW = {QW!r}
NHO = {NHO!r}
_g = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/model-00001-of-00002.safetensors", recursive=True) if "3b-instruct" in p]
assert len(_g) == 1, _g; _g = _g[0]
def _sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 24), b""): h.update(b)
    return h.hexdigest()
_r = "/tmp/hf/hub/models--Qwen--Qwen2.5-VL-3B-Instruct"; _v = "66285546d2b821cf421d4f5eb2576359d3770cd3"
os.makedirs(f"{{_r}}/refs", exist_ok=True); os.makedirs(f"{{_r}}/snapshots/{{_v}}", exist_ok=True); open(f"{{_r}}/refs/main", "w").write(_v)
for f, h in QW.items():
    _d = f"{{_r}}/snapshots/{{_v}}/{{f}}"
    if f in NHO: open(_d, "w", encoding="utf-8", newline="").write(NHO[f])
    elif not os.path.lexists(_d): os.symlink(f"{{_g}}/{{f}}", _d)
    assert _sha(_d) == h, f"DUNG: Qwen {{f}} khac ban G1 dung"
os.environ.update(HF_HOME="/tmp/hf", HF_HUB_CACHE="/tmp/hf/hub", HF_HUB_OFFLINE="1", TRANSFORMERS_OFFLINE="1")
print("[Qwen]", _g, len(QW), "tep khop sha256 · HF offline", flush=True)
'''
OFF_ = OFF.replace("\\", "\\\\").replace("{", "{{").replace("}", "}}")          # chèn vào chuỗi f''' của builder
MS = '"competition_sources": [], "kernel_sources": []'
def va(src, dst, prs):
    s = open(f"{R}/{src}", encoding="utf-8").read()
    for x, y in prs:
        assert s.count(x) == 1, (src, s.count(x), x[:80]); s = s.replace(x, y)
    compile(s, dst, "exec"); open(f"{H}/{dst}", "w", encoding="utf-8").write(s); print("ok", dst, hashlib.sha256(s.encode()).hexdigest())
GOC = ('R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))\nH = os.path.dirname(os.path.abspath(__file__))\n',
       'R, H = os.path.abspath(os.environ["REPO"]), os.path.dirname(os.path.abspath(__file__))   # 2x2: chỉ đọc REPO, chỉ ghi cạnh tệp này\n')
s = open(f"{R}/_bundles/ar_grpo/make_k4.py", encoding="utf-8").read()
chep = s[s.index('SRC1 = f"{R}'):s.index('PY = ("ar_grpo.py"')]; chep2 = 'for f in PY:\n    shutil.copy2(f"{R}/harness/{f}", f"{DS}/{f}")\n'
md = s[s.index('json.dump({"title": "ar-spice-v1"'):s.index("TAG = {a:")]
va("_bundles/ar_grpo/make_k4.py", "make_k4_2x2.py", [GOC,
   ('ARMS = os.environ.get("ARMS", "AR+B,MATCH").split(",")', 'ARMS = os.environ["ARMS"].split(",")\nassert ARMS == ["AR", "MATCH+B"], "2x2: chỉ được chạy AR,MATCH+B"'),
   ('DS, K = os.path.join(H, "ds"), os.path.join(H, f"k_{name}")\nos.makedirs(DS, exist_ok=True); os.makedirs(K, exist_ok=True)',
    'DS, K = f"{R}/_bundles/ar_grpo/ds", os.path.join(H, f"k_{name}")   # dataset G1 đã có trên trang2, chỉ kiểm lại, không chép\nos.makedirs(K, exist_ok=True)'),
   (chep, ""), (chep2, 'for f in PY:\n    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/{f}"), f\n'), (md, ""),
   ('import importlib.util\nSPL =', OFF_ + 'import importlib.util\nSPL ='),
   ("print(trl.__version__,", 'import importlib.metadata as im; print("sacrebleu", im.version("sacrebleu"), "accelerate", im.version("accelerate"), flush=True)\nprint(trl.__version__,'),
   ("    if time.time() - T_NB > CAT:\n", '''    for a, o, p in P:     # 2x2: chỉ cần ck400; learning rate hằng số nên dừng ở đây không đổi điểm lưu ck400
        x = f"{{o}}/checkpoint-400/trainer_state.json"
        if p.poll() is None and os.path.exists(x) and time.time() - os.path.getmtime(x) > 60:
            p.terminate(); p.wait(); print(f"  [{{a}}] da co ck400, dung nhanh nay", flush=True)
    if time.time() - T_NB > CAT:
'''),
   (MS, MS + ',\n           "model_sources": ["qwen-lm/qwen2.5-vl/transformers/3b-instruct/2"]')])
d = open(f"{R}/_bundles/ar_dev/make_k.py", encoding="utf-8").read()
dl = d[d.index("# ---- dữ liệu DEV-v3 ----"):d.index("# ---- adapter GRPO ----")]
chep3 = d[d.index("for f in PY:\n    shutil.copy2"):d.index('assert md5(f"{DS}/sft_final')]
va("_bundles/ar_dev/make_k.py", "make_k_2x2.py", [GOC,
   ('assert len(MODELS) == 2, MODELS', 'assert MODELS == ["ar_ck400", "matchpb_ck400"], MODELS\nassert os.environ.get("UGROUND") == "hf", "2x2: UGround chỉ có trên Hugging Face, cần người dùng duyệt rồi đặt UGROUND=hf"\nimport zipfile'),
   ('DS, K = os.path.join(H, "ds"), os.path.join(H, f"k_{name}")\nos.makedirs(DS + "/images", exist_ok=True); os.makedirs(DS + "/thesis/harness", exist_ok=True); os.makedirs(K, exist_ok=True)',
    'DS, DA, K = f"{R}/_bundles/ar_dev/ds", os.path.join(H, "ds_dev_ad"), os.path.join(H, f"k_{name}")   # DS: dataset ar-dev-v3 đã có; DA: adapter mới + cây trợ năng DEV\nos.makedirs(DA, exist_ok=True); os.makedirs(K, exist_ok=True)'),
   (dl, '''assert hashlib.sha256(open(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl", "rb").read()).hexdigest() == "58a3143d6036efa8f67f5bd6cb43d4778ad2a391c8b22df80dfffb00749a3eb6"
assert md5(f"{DS}/dev_v3.jsonl") == md5(f"{R}/runs/sa_spice_v3/split/dev_v3.jsonl")
taps = [json.loads(l) for l in open(f"{DS}/recs_tap.jsonl", encoding="utf-8")]; NT = len(taps); assert NT == 1338
sys.path.insert(0, f"{R}/harness")
import a11y_inventory as A11Y
os.environ["HF_HUB_OFFLINE"] = "1"
z = A11Y._zip(); need = sorted({A11Y.key_for(f"episode_{r['episode_id']}_screenshot_{r['step_id']}.png") for r in taps}); assert len(need) == NT
with zipfile.ZipFile(f"{DA}/a11y_dev.bin", "w", zipfile.ZIP_DEFLATED) as o:     # đuôi .bin để Kaggle không tự bung
    for n in need: o.writestr(zipfile.ZipInfo(n), z.read(n), zipfile.ZIP_DEFLATED)
'''),
   ('d = f"{DS}/ad/{mo}"', 'd = f"{DA}/ad/{mo}"'), (chep3, '''for f in PY:
    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/{f}"), f
for f in ("score_run.py", "metric_exec.py", "a11y_inventory.py"):
    assert md5(f"{R}/harness/{f}") == md5(f"{DS}/thesis/harness/{f}"), f
'''),
   ('M.update({f"ad/{mo}/adapter_model.safetensors": md5(f"{DS}/ad/{mo}/adapter_model.safetensors") for mo in MODELS if mo != "sftcont"})',
    'MA = {f: md5(f"{DA}/{f}") for f in ["a11y_dev.bin"] + [f"ad/{mo}/adapter_model.safetensors" for mo in MODELS]}'),
   ('json.dump({"title": "ar-dev-v3", "id": f"{user}/ar-dev-v3"', 'json.dump({"title": "ar-dev-2x2-ad", "id": f"{user}/ar-dev-2x2-ad"'), ('open(f"{DS}/dataset-metadata.json", "w")', 'open(f"{DA}/dataset-metadata.json", "w")'),
   ('for f in {PY!r}:\n    shutil.copy(f"{{D}}/{{f}}", f"{{W}}/{{f}}")\n', '''DA = [os.path.dirname(p) for p in glob.glob("/kaggle/input/**/a11y_dev.bin", recursive=True)]; assert len(DA) == 1, DA; DA = DA[0]
for f, h in {MA!r}.items():
    assert md5(f"{{DA}}/{{f}}") == h, f"DUNG: {{f}} lech ban may nha"
for f in {PY!r}:
    shutil.copy(f"{{D}}/{{f}}", f"{{W}}/{{f}}")
''' + OFF_.replace('os.environ.update(', '''from huggingface_hub import snapshot_download
print("UGround:", snapshot_download("osunlp/UGround-V1-2B", revision="ea7109f9573e5d8ee5170e425bd1fd73f2020e06", cache_dir="/tmp/hf/hub"), flush=True)   # ngoại lệ đã duyệt; sau dòng này là offline
os.makedirs("/tmp/hf/hub/models--osunlp--UGround-V1-2B/refs", exist_ok=True); open("/tmp/hf/hub/models--osunlp--UGround-V1-2B/refs/main", "w").write("ea7109f9573e5d8ee5170e425bd1fd73f2020e06")
_a = "/tmp/hf/hub/datasets--HarrytheOrange--parsed_AndroidControl"; _w = "131de08594daf4deb1b10091d50ec4cfc576b397"
os.makedirs(f"{{_a}}/refs", exist_ok=True); os.makedirs(f"{{_a}}/snapshots/{{_w}}", exist_ok=True); open(f"{{_a}}/refs/main", "w").write(_w)
shutil.copy(f"{{DA}}/a11y_dev.bin", f"{{_a}}/snapshots/{{_w}}/all_forest_dict.zip")
os.environ.update(''')),
   ('from huggingface_hub import snapshot_download\nprint("UGround:", snapshot_download("osunlp/UGround-V1-2B"), flush=True)\n', ""),
   ("import a11y_inventory as A11Y, score_run as SR\n", 'import a11y_inventory as A11Y, score_run as SR\nA11Y._ZIP = zipfile.ZipFile(f"{{DA}}/a11y_dev.bin")   # tiến trình này nạp huggingface_hub trước khi bật offline, nên trỏ thẳng\n'),
   ('f"{{D}}/ad/{{mo}}"]', 'f"{{DA}}/ad/{{mo}}"]'), ('"dataset_sources": [f"{user}/ar-dev-v3"]', '"dataset_sources": [f"{user}/ar-dev-v3", f"{user}/ar-dev-2x2-ad"]'),
   (MS, MS + ',\n           "model_sources": ["qwen-lm/qwen2.5-vl/transformers/3b-instruct/2"]')])
