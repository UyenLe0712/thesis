# Nếu lấy D.3 (AndroidControl, Phụ lục D.3; đúng tiêu chí đã dùng trong bài SOICT GUIStep) làm số chính thì các phép so chính đổi thế nào.
import sys;sys.path.insert(0,'harness')
import doc_luoi as D
F={'S1/101':'score_s1_seed101_raw.jsonl','SFT tiếp':'luoi/7_11/test_u_3/score_sft_tiep_101_test_raw.jsonl','ck500':'grpo_spice/score_ck500_test_raw.jsonl','Base':'score_base_raw.jsonl','câu chuẩn':'score_ceiling_human_raw.jsonl'}
X={n:D.nap(f) for n,f in F.items()};K=list(X['S1/101'])
for n in X: print(f'{n:10s}',{t:round(100*sum(X[n][k][c] for k in K)/len(K),2) for t,c in D.COT.items()})
for a,b in(('ck500','S1/101'),('ck500','SFT tiếp'),('SFT tiếp','S1/101'),('S1/101','Base')):
    for t,c in D.COT.items():
        if t!='D.3∧14%': s=D.so(X[a],X[b],c,K);print(f"{a} − {b} {t}: {s['delta']:+.2f} [{s['lo']:+.2f}; {s['hi']:+.2f}] p={s['p']:.2g}")
