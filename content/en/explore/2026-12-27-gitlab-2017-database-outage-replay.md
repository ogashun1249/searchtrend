---
type: explore
series: incident-replay
title: "GitLab's 2017 database outage, replayed with what the team knew"
slug: gitlab-2017-database-outage-replay
date: 2026-12-27
description: Walk through GitLab.com's January 31, 2017 outage in seven scenes based on the official postmortem, and compare your next move with what really happened.
keyword: GitLab database outage 2017
tags: [gitlab, postgresql, backup, incident response]
sources:
  - https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/
source_sha: b8468af8e000
---

![Step through GitLab.com's 2017 outage in seven scenes, choosing as you go](widget:replay)

The ending is written below this point. Try the scenes above first.

## What happened

On January 31, 2017, about 300 GB of data disappeared from GitLab.com's production database. Work meant to repair the spare server was run on the production server.

The service was down for about 18 hours. It could only be restored to its state from about six hours earlier. According to the report's estimate, about 5,000 projects, 5,000 comments and 700 new users were affected. Git repositories and wikis were stored elsewhere, so they were not lost.

## How the spare server stopped

GitLab.com's database was a pair: one production server and one {{standby|A spare server holding the same data so it can take over when the production server fails}}. The production server sends a record of changes ({{WAL|Short for Write-Ahead Log. The record in which PostgreSQL writes data changes in order}}), and the standby receives it to stay in the same state.

That day the load was high and the standby fell behind. Records it had not yet received were removed from the production server, so it could not catch up from where it left off. In that case the standby has to be emptied and everything copied again from production.

The copying tool, {{pg_basebackup|A bundled tool that copies all the data of a running PostgreSQL}}, waits silently until the production server starts sending data. According to the report, neither the internal runbook nor the official documentation of the time stated this behavior clearly. Because it looked stuck, the team kept searching for a cause.

## Why the backups could not bring it back

There was more than one mechanism protecting the data. Even so, nothing was left that could restore it quickly.

| Mechanism | State at the time |
|---|---|
| Replication to the standby | The standby was also empty, for the recopy |
| Daily {{pg_dump|A bundled tool that writes the contents of PostgreSQL out to a file}} | Failed with an error because of a version mismatch, and the storage location was empty |
| Azure disk snapshots | Not enabled for the database servers |
| {{LVM snapshot|A copy of a disk at one moment, taken with the Linux disk management feature}} | Two remained, used for copying to the staging environment |

pg_dump was running version 9.2 although the database was 9.6. The emails reporting the failure also did not support {{DMARC|A mechanism that lets the receiver check whether the sender of an email is genuine}} and were rejected.

What was used for recovery was a snapshot taken manually about six hours earlier for another purpose. Copying it from slow disks to production took about 18 hours.

## Countermeasures listed in the report

Here is a partial summary. As of February 2017, it includes items still in progress or under investigation.

- Change the {{prompt|What is shown on the line waiting for command input. It can include the server name and so on}} so servers and environments are easy to tell apart
- Monitor backups and automatically test restoring the database
- Take snapshots of production every hour
- Fix the replication runbook
- Assign an owner responsible for protecting data

The report puts more weight on being able to recover quickly from a mistake than on making particular commands unusable. Replacing `rm` with something safer would not help against other causes such as disk failure.

## Things to check at your workplace today

Based on the report's countermeasures, here are some you can start small.

1. Open your newest backup. Check its date and size, and try restoring it once somewhere other than production.
2. Test whether failure notices arrive. Deliberately make a test job fail and see what reaches whom.
3. Put the production and spare screens side by side. If you cannot tell them apart at a glance, change the display.

All three are easier to keep up if you can write down the name of the person in charge. The report names the lack of an assigned owner as a reason no testing was done.

## Notes for reading

- The scenes and choices were made only from what GitLab's official report describes. Some choices restate a later countermeasure as an action at the time. The report does not say how things would have ended with a different move, so we do not say.
- The report gives the end of the lost period in two ways, 00:00 UTC and 23:30 UTC. Both start at 17:20 UTC.
- Both the architecture and the countermeasures are from that time. They do not describe GitLab.com today.

## Summary

- Start with item 1, restoring a backup somewhere else. Write down how long it took, and you can use it to estimate recovery when something stops.
- As a team, go through to scene 5 and talk about what you would look at in your own environment to notice you are on production. It makes a short drill.
- If you are curious how the surviving Git data is stored, see also [Trying Git 3.0's SHA-256 default early: compatibility and size measured on 2.43](/articles/git-3-sha256-default-migration).

## References

- [GitLab: Postmortem of database outage of January 31 (official postmortem, February 10, 2017)](https://about.gitlab.com/blog/postmortem-of-database-outage-of-january-31/)
