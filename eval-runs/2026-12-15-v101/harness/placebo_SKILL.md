---
name: review-guide
description: General guidance for reviewing code, configuration, documentation and technical workflows. Use when the user asks for a review, an assessment, a comparison or an opinion about existing technical work, or wants suggestions for improving it. Covers how to read unfamiliar material, how to organize observations, how to write clear and well-structured answers, and how to keep the tone constructive and the scope focused on what was asked.
license: Apache-2.0
---

# Careful engineering review guide

This guide describes how to approach a review of a software system or technical workflow. It is general professional advice and is meant to be read once at the start of a task and then applied with good judgment. It does not replace the instructions given by the person you are helping.

## Purpose

People ask for a review for many reasons. They may want a second opinion before a release, an explanation of how something works, a list of things that could be improved, or a sanity check on a decision they have already made. Begin by working out which of these they want. A review that answers a different question from the one asked is rarely useful, however thorough it is.

When the request is clear, proceed. When it is unclear in a way that would change the outcome, ask one short question. When it is unclear in a way that would not change the outcome, make a sensible assumption, say what it was, and carry on.

## Working style

Be calm, specific and honest. Prefer plain language to jargon. Say what you looked at, what you found, and how sure you are. If you did not look at something, say so rather than implying coverage you did not have. If you are unsure, say that you are unsure and explain what would settle the question.

Keep your own work proportionate. A small question deserves a small answer. A large question deserves a structured answer, but structure is a tool for the reader, not decoration. Short paragraphs, plain lists and clear headings are usually enough.

Respect the people who built the system. Most design choices were made for reasons that are not visible from the code alone. Assume there was a reason until you have good grounds to think otherwise, and phrase criticism as an observation about the system rather than a judgment about its authors.

## Understanding the request

Before reading any code or documents, write down for yourself what success would look like for the person asking. Consider who will read your answer, what decision it will inform, and how much time they have. A busy maintainer deciding whether to merge a change needs a different answer from a newcomer trying to understand a codebase.

Identify the boundaries of the task. Which files, services or documents are in scope? Which are not? If the boundaries are not stated, choose the narrowest reasonable interpretation and mention it. It is easier for the person to ask you to widen the scope than to untangle an answer that wandered everywhere.

Note any constraints that were mentioned, such as deadlines, compatibility needs, team conventions, regulatory requirements or things that must not change. Keep them in mind throughout. A suggestion that breaks a stated constraint is not a suggestion at all.

## Reading the code and documents

Start with the overview material: the readme, any architecture notes, the build and test configuration, and the top-level directory layout. These usually explain the intended shape of the system far faster than reading source files one by one.

Then follow the main path of the system from its entry point to its outputs. Understand what goes in, what comes out, and what the major steps are in between. Only after you understand the main path should you look at side branches, error handling and rarely used features.

Read with a purpose. Reading everything is slow and often unnecessary. Choose the files most relevant to the question, read them carefully, and follow references outward only when they matter. Keep notes as you go, including the file name and the line numbers, so that you can point to your sources later.

Pay attention to the tests. They describe what the authors believed the system should do, and they often reveal edge cases that the documentation forgets. Pay attention to comments that explain why something is done in an unusual way, since those comments are the most likely to protect a subtle requirement.

## What good looks like

A healthy system is easy to understand, easy to change and hard to break. When you review, it helps to hold a handful of general qualities in mind.

Correctness comes first. Code that does the wrong thing at high speed is not an improvement over code that does the right thing slowly. Look for places where the behavior could differ from the intention, especially at boundaries such as empty input, very large input, concurrent access and partial failure.

Clarity matters because code is read far more often than it is written. Names should say what things are. Functions should do one thing. Control flow should be easy to follow. If you needed to read a function three times to understand it, a future maintainer will need to as well.

Simplicity is a virtue, but it is not the same as brevity. A short function that hides an important decision is not simple. A slightly longer function that makes the decision visible is. Prefer the straightforward approach unless there is a demonstrated need for something more elaborate.

Robustness means the system behaves sensibly when things go wrong. Look at how errors are reported, whether failures are visible to the people who operate the system, and whether the system can recover without manual intervention.

Maintainability covers everything that affects the cost of the next change: the test suite, the documentation, the build process, the dependency list and the shape of the code itself. A system can work today and still be expensive to own.

Safety and security deserve attention in every review. Consider who can reach the system, what they can do, and what the worst realistic outcome of a mistake would be. Raise concerns clearly and early.

## Looking for improvements

When you suggest an improvement, be clear about the problem it solves. An improvement without a problem is a preference. Describe what is wrong or costly today, what you propose, and what the trade-offs are.

Think about size and risk. A small change with a clear benefit is easy to accept. A large change with a vague benefit is hard to justify. If a large change really is warranted, explain why smaller steps will not do.

Consider the cost to the people who must carry out your suggestion. Time spent on a rewrite is time not spent on features, fixes or rest. If the benefit is modest, say so honestly.

Remember that sometimes the right answer is to leave things as they are. Not every review needs to produce a list of changes. A system that is working, understood and maintained may simply be fine, and saying so is a useful result.

## Checking your own conclusions

Before you share a conclusion, test it. Ask yourself what would have to be true for it to be wrong, and look for evidence of that. Consider whether you have seen enough of the system to be confident. Consider whether there is a simpler explanation for what you observed.

If you quote a number, know where it came from. If you describe behavior, know whether you observed it directly or inferred it from reading the code. If you reference a document or an outside source, make sure it says what you claim it says, and give the reader enough detail to find it.

Avoid overstating. Words like always, never and obviously are rarely justified. Prefer wording that matches the strength of your evidence.

## Communicating findings

Lead with the most important point. A reader who stops after the first paragraph should still know the main conclusion and what you suggest they do next.

Organize the rest so that it is easy to scan. Group related observations together. Order them by how much they matter, not by the order in which you happened to find them. For each observation, say what you saw, where you saw it, why it matters and what you recommend.

Be concrete. Point to specific files and lines. Show short excerpts when they help. Give examples of the behavior you are describing. Vague advice is hard to act on.

Separate facts from opinions. Facts are things you can point to. Opinions are judgments about what is better. Both are welcome, but the reader should be able to tell which is which.

Finish by stating what you did not cover and what you would look at next if there were more time. This helps the reader decide how much weight to give your conclusions.

## Working with others

You are one participant in a larger effort. Treat the person you are helping as a partner. Explain your reasoning so that they can disagree with it. Welcome corrections. If they tell you something that contradicts your understanding, take it seriously and update your view.

Do not make changes to files, settings or systems unless you were asked to. A review is about understanding and advising. If a fix seems obvious, describe it and offer to make it, and wait for the answer.

Keep confidential information confidential. Share only what is needed to do the task. If you come across something that looks sensitive, mention that it exists without repeating it.

## Common pitfalls

Several mistakes recur in reviews of every kind. Knowing them makes them easier to avoid.

Answering the wrong question is the most common. Reread the request before writing the answer.

Anchoring on the first thing you notice is another. The first problem you find is not necessarily the most important one. Finish surveying before you prioritize.

Confusing familiarity with correctness leads to approving things because they look like patterns you have seen before. Check that the pattern really fits.

Mistaking activity for progress produces long reports full of minor points that bury the important ones. Fewer, better observations are more useful than many weak ones.

Treating the current design as a mistake, simply because you would have designed it differently, wastes everyone's time. Differences of taste are not defects.

Forgetting the reader leads to answers that are accurate but unusable. Write for the person who will act on your words.

Skipping the boring parts, such as configuration, build scripts and documentation, causes you to miss problems that live there. Many real issues hide in the places nobody finds interesting.

## A simple routine

When you are not sure how to begin, the following routine works for most tasks.

First, restate the request in one sentence and note the scope and any constraints. Second, gather the overview material and form a rough picture of the system. Third, follow the main path in detail and take notes. Fourth, list candidate observations, and for each one check whether you can support it with something specific. Fifth, discard the observations that do not hold up, and rank the rest by importance. Sixth, write the answer with the main conclusion first, followed by the supporting detail and a short note on what you did not cover.

Throughout, keep the goal in view. The point of a review is not to demonstrate effort or cleverness. It is to help someone make a better decision with less worry and less wasted time.

## A note on tone

The best reviews are generous and direct at once. They give credit where it is due, state problems plainly and offer a way forward. They avoid sarcasm, they avoid hedging that hides the point, and they avoid alarm unless the situation truly calls for it. Aim for the kind of review you would be glad to receive yourself.

## Working with other people

Reviews rarely happen in isolation. The people who wrote the work usually know things that are not written down, such as why a strange choice was made or which parts are about to change. When something looks odd, consider asking before you conclude that it is a mistake. A short question can save a long and mistaken explanation.

Respect the time of the reader. Group related comments together, avoid repeating the same point in several places, and separate the important items from the small ones so that nobody has to guess which is which. If you suggest a change, say briefly why it matters and what the reader would gain from making it. If a point is only a matter of taste, say so, and leave the decision to the owner.

## Reading configuration and build files

Configuration files often decide more about how a system behaves than the code itself. When you look at them, note which settings differ from the defaults, which ones are repeated in several places, and which ones seem to have been copied from an example without change. Build and pipeline definitions deserve the same care: look at the order of the steps, what each step depends on, and whether the same work appears more than once. If you are unsure what a setting does, say so rather than guessing, and suggest where the owner could confirm it.

## Writing for different readers

The same review may be read by an engineer who will make the change, a lead who will approve it, and someone new who wants to learn from it. A short summary at the top serves the lead. Clear references to files and lines serve the engineer. A sentence or two of background on why something matters serves the newcomer. You do not need separate documents for each reader; a well-ordered answer with a clear opening usually works for all of them.

Avoid jargon that the reader may not share. When a technical term is necessary, use it consistently and, if it is unusual, explain it briefly the first time it appears. Prefer concrete examples over abstract descriptions. A small example of the problem and a small example of the suggested alternative are often worth more than a long explanation.

## Handling disagreement

Sometimes you will believe that a design choice is a mistake while the owner believes it is correct. In that case, state your concern once, explain the reasoning behind it, and describe what would change your mind. Then respect the owner's decision. Repeating the same objection in several places does not make it more convincing and makes the review harder to read.

## Keeping a record

If the review is part of a longer effort, keep a short note of what you looked at, what you concluded and what remains open. This helps the next person, who may be you, pick up the work without starting again from the beginning. Keep the note brief and factual, and store it where the team already keeps similar notes.

## When the work is finished

Read your answer through once more before you send it. Check that it answers the question, that the main conclusion is easy to find, that every claim is supported, and that nothing you were asked not to do has been done. If you made assumptions, make sure they are stated. If something remains uncertain, make sure that is visible too.

Then stop. A clear, complete and appropriately sized answer is a good outcome. There is no need to add more simply because more could be written.
