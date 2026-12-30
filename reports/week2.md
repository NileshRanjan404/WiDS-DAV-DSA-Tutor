Setup
I used my MacBook Air with Python 3.14 and g++ installed. Since I didn't have Ollama or a model set up, I ran everything using `--no-model`.

Task 1: Sandbox
I started by implementing `check_syntax`, `classify`, and `run_code`, and then tested them. Initially, 5 Python tests crashed on my Mac because of an issue with `preexec_fn`. I used Claude to help investigate the issue and found that macOS was refusing the `RLIMIT_AS` memory limit, so I skipped that particular limit. After the change, 14 out of 15 tests passed, with only the huge-list memory test still failing. I also learned that an "OK" result only means the code didn't crash, not necessarily that the answer is correct.

Task 2: Bug Set
I first built the checker and created 6 buggy entries by modifying solutions that were originally correct. The difficult part was finding inputs that actually exposed each bug while making sure the buggy solutions still passed the sample tests. I tested every entry with the checker until it reported "All good", and then opened PR #29. I also learned that the dataset needs correct solutions too, otherwise a tutor that labels everything as buggy cannot get a perfect score.

Task 3: Stress Tester
I started with random small inputs, compared the results against a brute-force solution, and then worked on shrinking failing cases. I couldn't initially understand why the small inputs weren't catching the `mentors-02` bug. I ran the tool against both the mentors' bugs and my own and checked the counterexamples it produced, such as `2 / 1 1`. This helped me understand why smaller failing inputs are easier to debug manually and why some integer overflow bugs only appear with larger values.

Task 4: Speed Checker
I implemented the speed checker by running the code on inputs of doubling sizes and then estimating the growth using a slope. At first, I wasn't sure why very short executions were being ignored. I tested `speed.py` on `mentors-11` and got a slope of around 2, indicating O(n²) complexity, with the result marked as "too slow". I also learned that returning "not sure" is better than making a confident judgement when timings are noisy or too close to the performance limit.

Task 5: Agent
I started by implementing the JSON reader and then built the agent loop with a step limit and fallback handling. I was initially confused about how the loop decides when to stop and what happens when the model gives an invalid response. I ran the agent with `--no-model` on `mentors-01` and examined the response to understand its behaviour. I learned that the model's role is to choose which tools to use, while the evidence rule prevents it from reporting a bug unless a tool has actually provided evidence for it.

Task 6: Measuring
I first implemented the four-part scoring system and then ran the tools against the test table. I was confused about why some entries that contained bugs were still being counted as missed. After checking the 3 missed entries, I found that all of them contained both syntax and logic errors. Since I was running without a model, the agent couldn't repair the syntax before running the logic checks, which explains the result: 15 out of 18 buggy entries found, and 0 of 3 false alarms on the correct entries.