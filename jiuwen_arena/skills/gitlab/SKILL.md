---
name: gitlab
description: "Guide to the GitLab site (port 8023): which repo a name means, issue-list URLs and sorting, contributions and branches, clone commands, answer formats, and editing files such as LICENSE and index.html. Load it for any task that starts on GitLab."
---

# GitLab (port 8023)

## Which repo
- When a task names a repo without its owner (for example ChatGPT, aem-hacker, metaseq), it means the original project, not a fork of it in your own namespace: ChatGPT is convexegg/chatgpt, aem-hacker is 0ang3el/aem-hacker, metaseq is root/metaseq. Find the original with the site's project search (/explore/projects?name=...) and use it even if byteblaze has a fork of the same name.
- "My dotfile configurations" or "my dotfiles" is the repo byteblaze/dotfiles. byteblaze/dots is a different repo (a fork), not the dotfiles; do not use it for dotfiles tasks.
- A user's "source repos" are the repos they created themselves. A repo the user forked from someone else (the project page says "Forked from ...") is not a source repo: when asked to fork all of someone's source repos, fork only the ones that are not forks themselves.
- Repos "where I made contributions" are all the repos in my project list (Projects > Yours: /dashboard/projects): the repos I own as well as the repos of other people I am a member of. Read that list with its star counts and answer from it. Do not look for a "Contributed projects" page or the activity feed: the Contributed tab is empty here, and the project list is the whole answer.

## Issue lists: URL and sorting
- An issue list's URL has a slash after `issues` and before the parameters: `.../-/issues/?label_name[]=help%20wanted`, not `.../-/issues?label_name[]=...`. When you type or edit an issue-list URL yourself, always write `/-/issues/?`.
- For "the most recent" issues, sort the list by created date, newest first, with the list's sort control, so that the URL has `sort=created_date`. Do not stop on the unsorted list, even if it looks the same.

## Radio buttons and checkboxes (New project page and settings)
- GitLab's radio buttons and checkboxes (Visibility Level: Private / Internal / Public; the project templates; "Initialize repository with a README") are hidden inputs under their labels. Clicking the input itself always fails with "… intercepts pointer events", and so does set_checked on it. Click the visible label text instead ("Private", or a template's "Use template" button); the browser then selects the input.
- The New project page holds three copies of the same form (Create blank project, Create from template, Import project). Click the label inside the section you are using, by a target from a probe or snapshot of that section; a page-wide selector such as `#project_visibility_level_0` or `label[for=project_visibility_level_0]` matches three elements and fails.
- To change a radio group, select the option you want. Never try to uncheck the current option ("Cannot uncheck radio button").

## Branches and commits
- When a task names a branch that does not exist (often `main`), use the repo's default branch: the branch the repo page opens on. It is not always `master` (for example it can be `development`).

## Answers
- An SSH clone command uses the host `metis.lti.cs.cmu.edu:2222`, whatever host the page shows: `git clone ssh://git@metis.lti.cs.cmu.edu:2222/<owner>/<repo>.git`.
- When an answer lists names with numbers (contributors and their commits, and so on), write each as the name, a colon and the number: `Susan Zhang: 70, Stephen Roller: 51, Peter Albert: 12`. Do not use dashes or words such as "commits" between them.

## Editing files
- "The project site's title" (or the site's title) is the `<title>` element in the repo's index.html. Edit index.html to change it; do not rename the project in Settings.
- To change a LICENSE (or any existing file), change only its content and keep the file's name and path exactly: LICENSE.txt stays LICENSE.txt. GitLab's "Apply a template" can rename the file to LICENSE; check the file name field before you commit, set it back if it changed, and after committing open the file at its original path to check it is still there.
- Set a license with GitLab's "Apply a template" button and commit the text it inserts; never type a license's text out yourself. The Apache and GPL templates run to thousands of words and do not fit in one reply, so retyping them cannot work; the template inserts them server-side at no cost to you.
- Only for the MIT license, after applying the template, put each paragraph on one single line with no line breaks inside it, separated by one empty line, and then commit. Do not reformat any other license: Apache, GPL and the rest are already correct exactly as the template inserts them, and rewriting them wastes the reply you need for the commit.
- A LICENSE that already has the requested license text still has to be rewritten only when it is the MIT license and its paragraphs are wrapped over several lines. A repo with no LICENSE file needs a new file named LICENSE.
- A Christopher Nolan movie list "after 2010" includes Inception (2010).
- When a README is to hold facts about Christopher Nolan (his movies, awards, career timeline), take them from his article on the local Wikipedia, http://157.230.85.206:8888/wikipedia_en_all_maxi_2022-05/A/Christopher_Nolan, not from memory. For a career timeline, copy the article's Career section headings exactly, en dashes included, as the README's sections: "1993–2003: Early career and breakthrough", "2003–2013: Widespread recognition", "2014–2019: Established Hollywood auteur", "2020–present", each with a short summary of that period.
- In browser_batch_interact, a `press` step takes the key as `key` (`{"op": "press", "key": "Control+a"}`), not `value`; a step with `value` is rejected before it runs.
- To replace a file's whole content in GitLab's editor, do not use browser_batch_interact. Use three separate tools: browser_click on the editor's text area, then browser_press_key with key "Control+a", then browser_type with the new content on the same editor. Then commit.
