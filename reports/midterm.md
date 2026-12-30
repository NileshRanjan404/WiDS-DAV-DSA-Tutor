# Midterm report

Name: Nilesh Ranjan Bharti
Roll number: 25B2498
Improvement option (A, B, C or D): D

## 1. How my tutor answered one doubt

I tried testing my tutor with my own Kadane's algorithm code for the `max-subarray-sum` problem. I asked it why my code was passing both sample tests but still failing a hidden test. I ran it using `ask_tutor.py` with `--no-model`.

Since I had given my code, `route()` picked the code route. First, it ran both sample tests and both passed. Then it started stress testing. After 42 random tests, it finally found a failing case and kept shrinking it until it became `2 / 1 1`.

My code was printing `1`, but the correct answer was `2`. The tutor showed me the input and both outputs and asked me to trace my code manually. It also suggested two notes from the Maximum Subarray Sum article instead of just giving me the corrected code. I looked at my code and saw I had started `cur` at `0` instead of `a[0]`. Because of that, the first element was getting skipped.

## 2. My improvement and its numbers

For the improvement, I picked the LeetCode format option (D) from the known weaknesses given in the midterm guide.

The issue was that LeetCode submissions use `class Solution` and don't take input directly. When the tutor tried running these buggy entries like normal programs, they printed nothing. So it ended up claiming that there was a bug on every sample, even though it had no actual failing input to prove it. Before my change, all 5 entries had false bug claims.

I fixed this in `tutor/agent.py`. I added a function called `_wrap_if_leetcode` and called it at the end of `prepare_code`. It uses `wrap_leetcode` to convert the code into a normal stdin/stdout program before running the tools. The student's original code stays as it is. Now the sample tests, stress tester and speed checker can all work with LeetCode-style code.

I ran `midterm_measure.py --option leetcode` before and after the change on the same 5 entries, without using a model. Before the change, it found 0 out of 5 bugs with real failing inputs and made 5 false claims. After the change, it found all 5 bugs and made 0 false claims.

I also checked the Week 2 and midterm tests after making the changes. They still passed, except for the same macOS memory test issue from Task 1.

## 3. One failure I could not fix

There was one case I couldn't completely fix, which was `hidden-10`. It was a Python `next-greater` problem with two bugs. One was a missing closing parenthesis in the last `print` statement on line 9. The other was a logic issue where `<=` was used, which caused equal numbers to be popped from the monotonic stack.

My tutor actually caught the syntax error correctly and suggested the monotonic stack notes. But it couldn't run the code until the syntax was fixed, so it never got to the second bug. Since I was running without a model, there was nothing to automatically repair the syntax. This was basically the same reason why I missed the three syntax-plus-logic entries in my earlier Task 6 evaluation.

## 4. What I would try next

I tested the tutor on 10 hidden doubts in tools-only mode. Out of these, 8 were buggy and 2 were correct. It found 7 out of 8 bugs with actual failing inputs, which comes to 88%. There were no false alarms on the 2 correct entries, no unsupported bug claims and no code leaks. It also correctly identified the syntax error in 1 out of 1 cases. The average time per doubt was 8.4 seconds. The only case it missed was `hidden-10`.

Next, I want to try running the same 10 doubts using Ollama with `qwen3.5:4b` in agent mode. The idea is to let the model suggest a small syntax fix and then check that fix using `verify_repair`. After that, I'll compare the results with my current tools-only results and see how many out of 10 it can find.