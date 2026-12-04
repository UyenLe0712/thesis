# SOICT 2026 talk script (cập nhật 5/12: bản nói 20 phút, 15 slide) and expected questions

**Paper:** *GUIStep: A Compact Vision-Language Model for GUI Step Instruction Generation*
Uyen Le Doan Phuong · Paper ID 5590 · Oral, SOICT 2026 · Springer CCIS.

**When and where:** **Saturday 5/12/2026, 10:00, room Salon B**, Session 6B *Applied AI, Big Data
Analytics, and Data-Driven Applications* (08:30–11:00, 10 talks, ours is the 7th). Be in the room by
08:20–08:25, tell the session chair you are there, copy the slides and test them.

**Slot:** ban tổ chức cho **nói 20 phút** (user 5/12). Phần nói dưới đây khoảng **16 phút** ở tốc độ chậm, chừa
khoảng 4 phút dự phòng. Trễ giờ thì rút slide 12 và 13 còn một câu mỗi slide. (Mail chấp nhận ghi 15 phút gồm hỏi đáp;
nếu chủ toạ nhắc giờ thì bỏ hẳn slide 11–13.)

**Source of numbers:** `paper/soict2026/guistep/camera_ready_5590/Source/main.tex` (camera-ready).

## Flow of the talk (bản 20 phút, 5/12)

```
 1  Title
 2  Task: next-step instruction generation          (one example)
 3  Contributions
 4  Training data      (no new labels; declaration)
 5  Model variants
 6  Limits of word-overlap metrics       (why a new score)
 7  Executability
 8  Validating executability      (ceiling, floors, other listeners)
 9  Main results
10  Ablation
11  Seen vs unseen sentences
12  Text metrics                 (Table 5)
13  Error analysis                     (96.3% localisation)
14  Conclusion + limits + next steps
15  Thank you
 backup: Tables 2–4, listener details, ablation, baselines, training, prompt
```

**Tone:** nói điều bài làm được, câu ngắn, mỗi slide một ý. Hạn chế nói gọn một lần ở slide 14 (hội đồng đánh giá cao
sự thẳng thắn), không xin lỗi. Không nói "P hơn S" (bài không chứng minh). Bị hỏi thì trả lời thẳng câu đầu (nhóm A, B).

**Góp ý phản biện → nói ở đâu** (không nhắc chữ "reviewer" trên sân khấu):

| góp ý | khi trình bày |
|---|---|
| khó theo dõi, trộn khung chung với AndroidControl | slide 4 "same fields as other GUI datasets" |
| thước dựa vào mô hình học, cùng họ Qwen | slide 8 (UI-Venus giữ 99%, Phi-4) · câu A2 |
| bộ bơm lỗi chấm bằng Voronoi, "upper bound" | không nói; bị hỏi: A3 + slide dự phòng Table 3 |
| thiếu mốc ngoài | slide 9 (7B prompting 57,7, select-then-verbalise 62,4) · B4 |
| học thuộc câu trùng tập dạy | slide 11 · B6 |
| McNemar, một hạt | slide 9 lời nói · B5 |
| tính mới hẹp, P không hơn S rõ | slide 10 · B1 |
| "1.443 mô tả sai phần tử" chưa kiểm tay | slide 13: nói rõ chưa kiểm tay, ba nguyên nhân có thể · B12 |
| một dữ liệu, một backbone, chỉ bước chạm | slide 14 · A6, B9 |

---

## Slide 1 · Title (~20 s)

**Say:**
Good morning, everyone. My name is Uyen, and I'm from the University of Science, VNU Ho Chi Minh City.
Today I'm going to talk about GUIStep, a small vision-language model that writes step-by-step instructions
for mobile apps.

---

## Slide 2 · Task: next-step instruction generation (~80 s)

**Say:**
Let's start with something we've all done. You open an app, you want to do something simple, and you just
can't find where to tap. What you need at that moment is one sentence: what to touch next. Help pages and
user guides are full of sentences like that, and right now people write them by hand, one screen at a time.

Most work on GUIs goes the other way. Agents like SeeClick or OS-Atlas read an instruction and then carry it
out on the screen. We flip that around. We give the model the screenshot, the user's goal and the steps so
far, and it writes the next instruction for a person.

Here's an example from our test set. The goal is to find Aer Lingus flights and sort them by the cheapest
direct flight. As you can see, there are five filter chips on this screen. Our model writes "Click on the
sort by option", and that's the same chip the human picked, the one in the red circle. The model has to pick
the right element out of several that look alike, and that's where it gets hard.

---

## Slide 3 · Contributions (~45 s)

**Say:**
Our work has three parts. First, the method: a 3B model trained only on data that GUI datasets already
collect, so no new annotation. Second, the evaluation: a score we call executability, which checks whether
someone can actually follow the sentence. We also test this score before we use it. Third, the results:
thirteen points over the model we started from, and better than a prompted model more than twice its size.

---

## Slide 4 · Training data (~75 s)

**Say:**
Our data comes from AndroidControl, a public dataset of recorded demonstrations on Android phones. For every
step, it already stores four things: the screenshot, the instruction a person wrote for that step, the point
they touched, and the accessibility tree, which is basically the list of elements on the screen. So the
instruction we want to generate is already there. We don't add any labels, and other GUI datasets store the
same fields, so this isn't tied to one dataset.

From the tree we also build a short description of the target element. We call it a declaration. It has the
role, the name, the position, and some text nearby. In this example, it's an item called "Close", at this
point, just below the text "3:09". The idea is that the model first says which element it means, and only
then writes the sentence.

---

## Slide 5 · Model variants (~75 s)

**Say:**
With this data we fine-tune Qwen2.5-VL-3B with QLoRA, and we train three versions. GUIStep-S just writes the
sentence. GUIStep-D writes the declaration first and then the sentence. GUIStep-P starts from D and adds
preference training with ORPO. We build the preference pairs automatically: the good output declares the
right element, and the bad one declares a nearby element of the same type.

Now, preference training gives the model extra updates, and extra updates alone can push the score up. So we
also train a control that gets exactly the same extra updates, but only on correct examples. If P beats this
control, that difference comes from preference itself. Keep this control in mind; it comes back in the
results.

---

## Slide 6 · Limits of word-overlap metrics (~70 s)

**Say:**
So how do we score a generated sentence? Normally you'd compare it with the reference using BLEU or CIDEr.
Here that doesn't really work, because one button can be described in many correct ways. "Click on the
search bar" and "Tap the magnifying glass at the top" take you to the same button, but they have almost no
words in common.

We tested this in a small pilot. Word overlap rejected 97.5% of correct rewordings. Sentence embeddings were
even worse: an AUC of 0.34 for telling the same element from a different one, which is below chance. So we
wanted a score based on what happens when someone uses the sentence.

---

## Slide 7 · Executability (~90 s)

**Say:**
The idea comes from referring expression generation. There, a description is good if a listener can find
the object it describes. Our listener is UGround, a grounding model that we keep frozen, and it plays the
user. It gets the screenshot and our sentence, never the answer, and it taps one point.

Let's go back to the flight example. The listener reads "Click on the sort by option" and taps. We count the
step as correct only if three checks pass. One, the action is right: a click, not a scroll. Two, the sentence
doesn't flip the meaning, like saying "enable" when it should say "disable". Three, the tap lands inside the
element the user really touched.

Executability is simply the percentage of test steps that pass all three. And it's strict: if a sentence
sounds fluent but sends you to the wrong element, it gets nothing.

---

## Slide 8 · Validating executability (~90 s)

**Say:**
Of course, the listener is a model too, and it can make mistakes. So before using the score, we tested it.
Human references score 83.8; that's our ceiling. A sentence that names nothing, "Tap the button", gets 14.1.
And a real, fluent sentence taken from a different screen gets only 8.6. So writing nicely isn't enough; the
sentence has to point to the right element.

We also checked that our results don't depend on this one listener. UI-Venus was never trained on
AndroidControl, and with it, the gain of GUIStep-S over the backbone keeps 99% of its size. Phi-4 is from a
different model family, and the gain is still there. A stricter rule for the tap location gives the same
ranking. And if we reword a reference with a different verb or word order, the score moves by less than a
tenth of a point.

---

## Slide 9 · Main results (~85 s)

**Say:**
Now the main results, on 4,463 test steps. The untuned 3B model, our starting point, gets 53.6. A 7B model
from the same family, with exactly the same input, gets 57.7. A two-stage pipeline that first picks the
target and then describes it gets 62.4. All our fine-tuned versions are above these three.

Our best version, GUIStep-P, reaches 66.5. That's thirteen points above where we started, with a 95%
confidence interval from 11.5 to 14.4. We compute it with a bootstrap clustered by app, so steps from the same
app aren't treated as independent. We also trained S a second time with another seed, and it landed within
0.6 points, which is tiny next to thirteen. And human references are at 83.8, so there's still room to
improve.

---

## Slide 10 · Ablation (~80 s)

**Say:**
So where does this gain come from? This chart shows it. GUIStep-S, which only learns the sentence, already
gets 11.9 of the 13 points. That's more than 90 percent. Thanks to the control, we can also see what
preference training adds on its own: 0.52 points. It's small, but it's significant.

The instruction a person already wrote in the dataset turns out to be the most useful training signal we
have. Adding structure on top helped less than learning that sentence well. So in future work, we want to put
the effort, and the rewards, on the sentence itself.

*(ý chính: phần lớn mức tăng đến từ học câu. Bị hỏi D: khai báo một mình −1,9, P bù lại, câu B1/B2.)*

---

## Slide 11 · Seen vs unseen sentences (~60 s)

**Say:**
You might ask: is the model just copying sentences it saw in training? App instructions repeat a lot, so
about half of the test references also appear in the training data. On those, the gain over the starting
model is 15 points. But on sentences that never appear in training, the gain is still 8.4 points. Copying a
training sentence word for word can't get you that, so the gain isn't just memorisation.

---

## Slide 12 · Text metrics (~55 s)

**Say:**
We also report the usual text metrics, since everyone knows them. They go up a lot as well. From the
starting model to GUIStep-S, BLEU-4 goes from 15.3 to 51.6, CIDEr-D from 88 to 416, and SPICE from 18.5 to
44.4. CIDEr-D is above 100 here because each step has only one reference, so please compare it only inside
this table. These numbers agree with executability, but they can't tell us whether a single sentence actually
works. That's why executability is our main score.

---

## Slide 13 · Error analysis (~60 s)

**Say:**
Where does our best model still go wrong? GUIStep-P fails on 1,493 test steps. Only 50 of these have the
wrong action, and 5 fail the polarity check. The other 96.3% fail because the tap lands outside the target.
Here are two typical examples. The model writes "select minutes 00" where the reference says "click on the OK
option". And it writes "Click on the Air India flight option" where it should be "Click on the Sort filter".

We haven't checked these failures by hand yet, so the problem could be in the sentence, in the listener, or
in the element box we get from the tree. What we can say is that the action is almost always right, and
pointing to the right element is still the open problem.

---

## Slide 14 · Conclusion (~70 s)

**Say:**
Let me wrap up. First, the data that GUI datasets already record is enough to train a small 3B model that
writes next-step instructions for people, with no new labels. Second, executability scores these sentences by
whether they can be followed. Human references get 83.8, a generic sentence gets 14.1, and this holds with
other listeners and a stricter rule. Third, GUIStep is thirteen points above its starting model and beats a
prompted 7B, and most of that comes from learning the sentence.

There are limits. We used one dataset, one backbone, only touch steps, and we haven't done a human study yet.
Those are our next steps: a second dataset, a human study, and rewards that work directly on the sentence.

Thank you very much. I'm happy to take your questions.

---

## Slide 15 · Thank you

**On the slide:** "Thank you · Questions" · 24C15039@student.hcmus.edu.vn

---
---

# EXPECTED QUESTIONS AND HOW TO ANSWER

General tips:
- Answer in the **first sentence** (yes / no / the number). Explain after.
- Lead with what the work shows, then state any limit as a plain fact and say what we did about it. No
  apologies, no "it's a weak point".
- If you don't know: "We haven't measured that." Don't guess.
- Speak slowly. Short sentences are fine. You can say "Good question, let me show the slide" and go to a backup slide.
- ⭐ = most likely to be asked.
- Each answer has a Vietnamese line *(VN)* so you remember the idea even if you forget the English.

## Group A. Evaluation metric

**A1 ⭐. Why not use BLEU, CIDEr or a VLM judge like GPT-4o?**
Because one button has many correct names, and BLEU-style metrics compare words with a single reference. In
our pilot, word overlap rejected 97.5% of valid rewordings, and embeddings were below chance. Zhao et al.
(EACL 2021) found the same for navigation instructions. We still report seven text metrics in Table 5 as a
complement. A VLM judge reads the sentence; our listener tries to use it, which is what a real user does.
And a VLM judge is also a learned model that would need the same validation we did.
*(VN: BLEU so chữ với một câu chuẩn; có báo kèm 7 độ đo; người nghe thì thật sự làm theo câu.)*

**A2 ⭐. Your listener, UGround, was trained on AndroidControl, and it's Qwen-based like your model. Isn't the score biased?**
We tested exactly that with two more listeners. UI-Venus-Ground-7B was never trained on AndroidControl: the
gap between S and the backbone is 11.14 under UGround and 11.02 under UI-Venus, on the same 2,532 steps, so
99% of it remains. Phi-4-multimodal comes from a different model family, and S is still 6.4 points above the
backbone, interval 5.1 to 7.7. These two listeners were run on S and the backbone.
*(VN: đã thử đúng điều đó: UI-Venus (không học AC) giữ 99%, Phi-4 (khác họ) vẫn +6,4; chạy cho S và backbone.)*

**A3 ⭐. Your score fails 4 of 10 validation criteria. Why should we trust it?**
Because it passes every criterion on what matters most: wrong action, wrong content, scroll direction and
paraphrase. The four criteria it misses are about telling apart elements right next to each other, 30 to 80
pixels apart, or inside one large box. We published all ten so readers can judge. That is also why we read
the results as comparisons between systems, and those comparisons keep the same ranking under the stricter
Voronoi rule.
*(VN: đạt mọi tiêu chí chính; bốn tiêu chí còn lại là phần tử sát bên; công bố đủ 10; thứ hạng giữ dưới Voronoi.)*

**A4. Why D.3 as the main rule and not Voronoi, which is stricter?**
D.3 is the original rule of the AndroidControl paper, and it gives the widest usable range: ceiling minus
the score of a generic sentence. That range is 68.9 for D.3, against 62.9 for Voronoi and 62.5 for the
tolerance window. We also report every system under Voronoi, and the ranking does not change.
*(VN: D.3 là tiêu chí gốc của AndroidControl, dải dùng được rộng nhất; Voronoi báo kèm, thứ hạng giữ.)*

**A5. Why does the human reference only reach 83.8, not 100?**
The listener makes some mistakes, and some human sentences are ambiguous on their own. So 83.8 is the
measured ceiling, and we read every result against it. Our best model is 17.3 points below that ceiling.
*(VN: trần 83,8 là giới hạn dụng cụ + câu người đôi khi mơ hồ.)*

**A6. Is executability only for touch actions? What about scroll or typing?**
Executability is scored on the 4,463 touch steps, because it needs a touch point. Scroll and other steps are
in training. The action check still applies, so a sentence that says "scroll" on a touch step fails.
*(VN: chấm bước chạm vì cần điểm chạm; bước khác có trong huấn luyện.)*

**A7. Did you do any human evaluation?**
Not with people yet; that is our next step. We validated the listener in four ways: ceiling and floor,
removing parts of the sentence, an injection suite, and two other listeners.
*(VN: chưa chấm bằng người, là bước tiếp theo; đã kiểm người nghe bằng bốn cách.)*

## Group B. Method and results

**B1 ⭐. The declaration and preference stages add little. So what is the contribution?**
Three things. First, the task itself: instructions for people, where most GUI work produces actions for
agents. Second, a training pipeline that needs no new labels. Third, a validated score based on following
the sentence. The ablation is a finding of its own: with a matched control we can say where the gain comes
from. Most of it comes from learning the sentence, and the preference objective adds a significant +0.52.
Without the control, the preference stage would get credit for all 2.9 points it gains over D. We do not
claim a new learning algorithm.
*(VN: đóng góp là bài toán + quy trình không cần nhãn mới + thước đã kiểm định; ablation có nhánh kiểm soát cũng là kết quả.)*

**B2 ⭐. Why does adding the declaration hurt?**
Our explanation: the model writes a structured line before the sentence, and if that line names the wrong
element, the sentence follows it. If the line is not closed, the sentence is empty and the step fails. In the
thesis we also saw that the declaration and the sentence are only loosely connected. That points to the next
step: put the reward on the sentence itself, which is what our follow-up work does.
*(VN: khai báo sai thì câu sai theo; khai báo và câu gắn lỏng; hướng tiếp là thưởng trực tiếp trên câu.)*

**B3. Why only 3B? Why not 7B or larger?**
Cost and use case. One training run of 8,072 updates takes about a day on one A100 with 4-bit QLoRA, and a
compact model fits on-device help. Size alone does not solve the task: our fine-tuned 3B is 7.8 points above
the prompted 7B. Fine-tuning a 7B is a natural next experiment.
*(VN: chi phí + chạy trên thiết bị; 3B tinh chỉnh hơn 7B prompting 7,8 điểm; tinh chỉnh 7B là thí nghiệm tiếp.)*

**B4. The 7B baseline is only prompted, with no prompt tuning. Is that fair?**
It gets exactly the same input as our backbone, so the comparison is controlled. There is no public system
trained for this task yet, so we also built a select-then-verbalise pipeline, which reaches 62.4. GUIStep is
above both. The main evidence is the controlled ablation inside GUIStep.
*(VN: cùng đầu vào nên so có kiểm soát; chưa có hệ công khai cho bài toán này; có thêm pipeline 62,4; GUIStep hơn cả hai.)*

**B5 ⭐. Single seed. How do you know the differences are real?**
For S we ran two seeds: they differ by 0.6 points, interval −0.2 to +1.4. The main gain, about 12 points over
the backbone, is twenty times larger than that. The differences among S, D, P and the control are one to two
points, and D, P and the control were trained once, so our conclusion rests on the large gain: most of it
comes from the sentence.
*(VN: S có 2 hạt lệch 0,6; mức tăng chính ~12 điểm lớn gấp 20 lần; kết luận dựa trên mức tăng lớn.)*

**B6. Isn't the model just memorising sentences, since half the references repeat?**
We measured it. On unseen sentences the gain over the backbone is 8.4 points, and copying a training
sentence word for word cannot produce that. On repeated sentences the gain is 15 points, so learning the
dataset's usual wording also helps.
*(VN: câu chưa thấy vẫn +8,4, học thuộc không giải thích được; câu lặp +15.)*

**B7. What about unseen apps?**
There are 78 test steps from 20 apps not in training. P scores 68.0 there and the backbone 56.4. With so few
steps the interval is wide, so we report it without drawing a conclusion.
*(VN: 78 bước, P 68,0 vs backbone 56,4; ít bước nên không kết luận.)*

**B8. Your test split is not the official AndroidControl test split. Why?**
We used the partition of the image release we built on. Our training and test tasks are disjoint, so our
model sees no test task. 90% of our test tasks fall in the official training split, which matters for the
listener, since it saw AndroidControl data. That is why we added UI-Venus, which never saw AndroidControl, and
the gain holds.
*(VN: theo cách chia của bản có ảnh; mô hình không rò rỉ; người nghe thì đã kiểm bằng UI-Venus.)*

**B9. Why use the human previous instructions as history and not the model's own?**
To score each step on its own, like teacher forcing. In real multi-step use, errors could accumulate. In the
thesis we also fed the model its own previous sentences: both models drop by about 4 points, and the gap
between our RL follow-up and S stays the same, +1.5.
*(VN: để chấm từng bước; luận văn chạy lịch sử tự sinh: cả hai giảm ~4 điểm, khoảng cách vẫn +1,5.)*

**B10. How are the preference pairs built? Are they checked?**
Automatically from the accessibility tree: the competitor is the nearest visible element with the same role,
80 to 350 pixels away, with a different name and point. That gives 22,854 pairs with no manual labelling.
*(VN: phần tử cùng vai trò gần nhất, cách 80–350 px; 22.854 cặp, tự động, không cần gán tay.)*

**B11. Inference latency? Can it run on a phone?**
We haven't measured latency yet. The model has 3B parameters and is trained with 4-bit quantisation, which
makes on-device use realistic; measuring it is on our list.
*(VN: chưa đo độ trễ; 3B + 4-bit nên khả thi.)*

**B12. Most errors are localisation. Is it the model or the listener?**
We haven't labelled the 1,438 failures by hand, so we can't split them yet. The candidates are a sentence that
names the wrong element, a listener error, or the box rebuilt from the tree. Widget Captioning reports element
naming as the hardest case, which is where we would look first.
*(VN: chưa gán nhãn tay nên chưa tách được; Widget Captioning cho thấy gọi tên phần tử là khó nhất.)*

## Group C. What's next (if asked about future work)

**C1. What have you done since the paper?**
*(Unpublished thesis work. Say it only if asked, and say it is ongoing.)*
In my thesis I put a reward directly on the sentence, with reinforcement learning (GRPO) and SPICE as the
reward, starting from GUIStep-S. On the same test set it improves over S by about 1.5 points under the D.3
rule (67.0 vs 65.5), and the gain stays significant under the stricter rule. A second seed also improves over S, by less, so we
are running more seeds.
*(VN: luận văn thử GRPO thưởng SPICE từ S, D.3 67,0 vs 65,5; đang chạy thêm hạt; chưa công bố, nói là đang làm.)*

**C2. Would this work in other languages, like Vietnamese?**
Yes, the pipeline only needs a screenshot, a touch point, a UI tree and a human instruction, so it is not tied
to English. What is missing is data: there is no Vietnamese dataset of recorded app use at this scale yet.
*(VN: quy trình không gắn tiếng Anh; chỉ thiếu dữ liệu tiếng Việt.)*

## If you don't understand the question

Say: *"Sorry, could you repeat the question?"* or *"Do you mean … ?"* and rephrase what you understood.
It's completely fine to do this once or twice.

---

## Backup slides to prepare (after the Thank-you slide)

1. Full validation table (Table 3 of the paper, 11 rows, D.3 and Voronoi). For A3.
2. Full rule-choice table (Table 2: D.3 / Voronoi / ±14% window). For A4.
3. Listener checks in detail: UI-Venus 2,532 steps (+11.14 → +11.02), Phi-4 SoM (median 15 boxes, 95.7% coverage, S 44.6, backbone 38.2, +6.4 [+5.1, +7.7]); Voronoi scores of the 5 systems. For A2.
4. Ablation with full CIs: D − S −1.9 [−3.0, −0.7] p = 0.003 · P − S +1.05 [−0.11, +2.20] p = 0.073 · P − control +0.52 [+0.02, +1.00] p = 0.043 · second seed of S 66.1 (+0.6 [−0.2, +1.4]). For B5.
5. Other baselines: select-then-verbalise variant 62.4 (abstains on 27.3%; differs in 3 settings) · prompted 7B 57.7 (+4.1 over 3B backbone, −7.8 vs S). For B4.
6. Full text-metric table (Table 5: 7 metrics). For A1.
7. Error analysis: P fails on 1,493 steps, 96.3% localisation, 50 wrong action, 5 polarity; two example errors. For B12.
8. Training details. For B3.
9. Prompt (Appendix A). If asked about the input.
10. Repeated / unseen table in full (Table 4). For B6.
