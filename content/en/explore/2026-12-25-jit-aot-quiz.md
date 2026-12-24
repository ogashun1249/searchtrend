---
type: explore
series: quiz
title: "JIT vs AOT quiz: 5 questions on when code becomes machine code"
slug: jit-aot-quiz
date: 2026-12-25
description: When does your code become machine code? A 3-minute, five-question quiz on JIT (converts while running) vs AOT (converts before), with reasons and sources.
keyword: JIT vs AOT
tags: [jit, aot, compilers, quiz]
sources:
  - https://developer.mozilla.org/en-US/docs/Glossary/Just_In_Time_Compilation
  - https://v8.dev/blog/maglev
  - https://www.graalvm.org/latest/reference-manual/native-image/metadata/Compatibility/
  - https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/
  - https://www.graalvm.org/latest/reference-manual/native-image/optimizations-and-performance/PGO/
  - https://bun.com/bun-aot-how
source_sha: 9499375d5af5
---

![A five-question, four-choice quiz on the difference between JIT and AOT](widget:quiz)

The answers are written below this point. Try the five questions above first.

## The difference between JIT and AOT

Both convert code into {{machine code|A sequence of instructions a CPU can read and run directly, made by converting code people write}}. What differs is when they convert it.

| | JIT (Just-in-Time) | AOT (Ahead-of-Time) |
|---|---|---|
| When it converts | While the program is running | Before it runs |
| Strength | Conversion tuned to how the program actually behaves | Fast startup, less memory |
| Watch out for | Needs warm-up time before reaching full speed | Struggles with code added at run time |

The table summarizes general tendencies based on the .NET and GraalVM documentation. Which is faster depends on the program and how long it runs.

## Answers and explanations

### Question 1: How does a JIT decide what to compile?

The answer is "It watches the program run and picks the parts that run often".

The conversion itself takes time. Converting code that runs only once may not pay off. So a JIT usually looks for code that runs many times (hot spots) and converts it when the speed gained outweighs the effort ([MDN](https://developer.mozilla.org/en-US/docs/Glossary/Just_In_Time_Compilation)).

### Question 2: What if V8's guess is wrong?

The answer is "It stops running that machine code and goes back to unoptimized execution".

{{V8|The software that runs JavaScript in Chrome and others. It also makes machine code with a JIT}} first runs the code with an {{interpreter|Software that runs a program while reading it, without first converting the whole program to machine code}} and records the shapes and types of values. From that record it guesses that "next time will be the same" and makes specialized, fast machine code.

Going back to the original execution when the guess is wrong is called deoptimization ([V8 blog](https://v8.dev/blog/maglev)).

### Question 3: Why is loading code at run time a poor fit?

The answer is "It assumes all the code to be used is known at compile time".

{{GraalVM Native Image|A tool that converts a Java program into a machine code executable before it runs}} finds only the code reachable from the entry point and turns it into machine code. The premise that no new code arrives later is called the closed-world assumption ([GraalVM Compatibility Guide](https://www.graalvm.org/latest/reference-manual/native-image/metadata/Compatibility/)).

.NET Native AOT also lists the lack of dynamic loading and run-time code generation as limitations ([Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/)).

### Question 4: What information does AOT lack?

The answer is "A record of how often each branch and function was actually used".

Just looking at the code does not tell you which side of an `if` is taken more often. A JIT can count while the program runs, but AOT has to decide before it runs.

{{PGO|Short for Profile-Guided Optimization. A method that uses records from actually running the program to improve the conversion}} closes this gap by handing AOT the records of a trial run. Passing records from usage that differs from production can backfire ([GraalVM's PGO page](https://www.graalvm.org/latest/reference-manual/native-image/optimizations-and-performance/PGO/)).

### Question 5: What if you use new Function in Bun 1.5?

The answer is "It runs, but no JIT turns it into machine code".

`bun compile` is an experimental feature of {{Bun|Software that runs JavaScript and TypeScript programs. It can also install packages and bundle files}} that converts JavaScript to machine code ahead of time. The output file contains no JIT. A function made from a string with `new Function` is run by the interpreter ([Bun's explanation](https://bun.com/bun-aot-how)).

Measuring a compute loop with Bun 1.5.0 on our machine took 204–264ms. Regular Bun, which has a JIT, took 91–93ms, so it is more than twice as slow. This is a single loop, and other work may not show the same ratio.

There is an exception. If the contents of the string can be computed at compile time, it becomes machine code up front. The test environment and an example where startup got faster are in [Bun 1.5 measured: bun compile cuts Express startup to about 1/4](/articles/bun-1-5-compile-aot-benchmark).

## Summary

- For commands that finish quickly, measuring startup time first makes it easier to judge whether AOT fits.
- Before trying AOT, search your code, including the packages you use, for places that load or generate code at run time.

## References

- [MDN: Just-In-Time Compilation (JIT)](https://developer.mozilla.org/en-US/docs/Glossary/Just_In_Time_Compilation)
- [V8: Maglev - V8’s Fastest Optimizing JIT](https://v8.dev/blog/maglev)
- [GraalVM: Native Image Compatibility Guide](https://www.graalvm.org/latest/reference-manual/native-image/metadata/Compatibility/)
- [Microsoft Learn: Native AOT deployment](https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/)
- [GraalVM: Profile-Guided Optimization](https://www.graalvm.org/latest/reference-manual/native-image/optimizations-and-performance/PGO/)
- [Bun: How Bun's ahead-of-time compiler works](https://bun.com/bun-aot-how)
