---
type: explore
series: mini-tools
title: How many digits for a Git short hash? A commit-count calculator
slug: git-short-hash-length-calculator
date: 2026-12-23
description: A calculator for whether 7 digits is enough for a Git short hash. Compare the digits needed, collision probability and what Git picks automatically.
keyword: git short hash length
tags: [git, hashing, version control, calculator]
stack: [git 2.43.0, JavaScript, Python 3]
sources:
  - https://git-scm.com/docs/git-config
  - https://git-scm.com/docs/git-rev-parse
  - https://git-scm.com/docs/git-count-objects
  - https://git-scm.com/docs/hash-function-transition
  - https://git-scm.com/book/en/v2/Git-Tools-Revision-Selection
  - https://github.com/git/git/commit/e6c587c733b4634030b353f4024794b08bc86892
  - https://raw.githubusercontent.com/git/git/v2.43.0/object-name.c
  - https://lkml.iu.edu/hypermail/linux/kernel/2412.0/07364.html
  - https://people.kernel.org/kees/colliding-with-the-sha-prefix-of-linuxs-initial-git-commit
  - https://en.wikipedia.org/wiki/Birthday_problem
source_sha: fdf26a9e251c
---

![Calculate the short hash digits you need and the collision probability from your commit count](widget:calculator)

The short ID shown by `git log --oneline` is just the beginning of a {{hash|A fixed-length value computed from the content of data. Git uses it as the ID of commits and other items}}. Git lengthens it until it is unambiguous at the moment it is shown, so you rarely have trouble on today's screen.

The trouble comes after you copy it into a ticket or a runbook. As the repository grows, a 7-digit ID you wrote long ago can come to match two things.

## How to choose the answer

The number of digits changes a lot depending on what you want to avoid.

| What to avoid | When it fits |
|---|---|
| Any pair colliding | Short IDs used as keys in scripts or databases |
| The one you wrote colliding | Occasionally writing one in a ticket or note that people read |

In the example of 10,000 commits (expected to double), you need 11 digits for no pair at all to collide. If you only care about the one you wrote, the chance of a collision is 0.06% even with 7 digits.

If you hand the ID to a machine, the safe choice is to use all the digits without shortening.

## How the calculation works

Commits are not the only thing counted. A short ID must be distinguishable among all the {{objects|The units of data Git stores. There are four kinds: commits, folder structure (tree), file content (blob) and tags}} in the repository.

With d hexadecimal digits there are 16 to the power of d possible IDs. With n objects, the probability is given by the following approximation, the formula for the so-called {{birthday problem|The question of how likely it is that two people in a group share a birthday. A match occurs with fewer people than intuition suggests}}.

```text
Probability that any pair collides        = 1 - exp( -n(n-1) / (2 × 16^d) )
Probability that the one you wrote does   = 1 - exp( -(n-1) / 16^d )
```

The answer is the smallest d that falls below the probability you accept. When it is less than 7, the tool shows 7.

When you enter a commit count, it is multiplied by 8 to get the object count. That is because Linus Torvalds wrote in December 2024 that commits are about one eighth of all objects in the Linux kernel. The ratio varies with how many files each change touches, so for accuracy enter the number from `git count-objects -v`.

## How it differs from Git's automatic setting

If `core.abbrev` is not set, Git decides the number of digits from the approximate number of objects in {{packs|Files that compress many objects into one. They are created by git gc and clone}}. The source code halves the number of bits in the binary form of the count, rounds up, and uses 7 as the minimum.

We checked this with git 2.43.0 on repositories containing only files with different content. It uses 7 digits at 16,383 objects and changes to 8 at 16,384. At 300,000 it was 10 digits.

In the 300,000-object repository we also counted the pairs with the same prefix.

| Digits | Pairs that actually collided | Expected by calculation |
|---|---|---|
| 7 | 161 | 167.6 |
| 8 | 9 | 10.5 |
| 9 | 1 | 0.65 |

Passing a colliding 7-digit ID to `git cat-file` stopped with `short object ID 646cc3b is ambiguous`. Printing the same one with `git rev-parse --short=7` returned it lengthened to 8 digits. The number given to `--short` means "at least this many digits".

The automatic setting looks only at the current count and does not allow for later growth. If you write IDs somewhere that lasts, you can pass the tool's digit count as `--short=11`, or fix it with `git config core.abbrev 11`.

## Assumptions and limits

- This is a probability calculation that assumes hash values are spread evenly. Even at the digit count shown, there is no guarantee of no collision.
- It cannot prevent deliberate collisions. In December 2024, Kees Cook made a commit sharing the first 12 digits with Linux's first commit, in about 6 hours on a single GPU.
- Switching to SHA-256 does not change how likely accidental collisions are when you cut to the same number of digits. The full ID grows from 40 to 64 digits, but the number of possibilities for the part you use stays the same. Recomputing the 300,000 IDs with SHA-256 gave 171 colliding pairs at 7 digits, close to the 161 with SHA-1. The migration is covered in [Git SHA-256 default in Git 3.0: compatibility and size on 2.43](/articles/git-3-sha256-default-migration).
- If the collision is only with a different kind of object, someone looking for a commit can tell them apart. In that respect this tool's answer is on the strict side.

## Summary

- First check the counts in your own repository with `git count-objects -v` and enter them in the fields above.
- Where people will read it, add the commit subject next to the short ID so you can still find it if there is a collision.

## References

- [git-config (core.abbrev)](https://git-scm.com/docs/git-config)
- [git-rev-parse (--short)](https://git-scm.com/docs/git-rev-parse)
- [git-count-objects](https://git-scm.com/docs/git-count-objects)
- [Git hash function transition (SHA-1 is 40 digits, SHA-256 is 64)](https://git-scm.com/docs/hash-function-transition)
- [Pro Git: Revision Selection (on short IDs)](https://git-scm.com/book/en/v2/Git-Tools-Revision-Selection)
- [The change that sets the default length from the object count (git commit)](https://github.com/git/git/commit/e6c587c733b4634030b353f4024794b08bc86892)
- [object-name.c in git 2.43.0 (the code that decides the length)](https://raw.githubusercontent.com/git/git/v2.43.0/object-name.c)
- [Linus Torvalds's email (December 5, 2024, kernel counts and digits)](https://lkml.iu.edu/hypermail/linux/kernel/2412.0/07364.html)
- [Kees Cook: making a commit that collides in 12 digits](https://people.kernel.org/kees/colliding-with-the-sha-prefix-of-linuxs-initial-git-commit)
- [Birthday problem (the approximation)](https://en.wikipedia.org/wiki/Birthday_problem)
