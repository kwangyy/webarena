---
name: gitlab
description: Guide to the GitLab site (port 8023): which repo a name means, issue-list URLs and sorting, contributions and branches, clone commands, answer formats, and editing files such as LICENSE and index.html. Load it for any task that starts on GitLab.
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

## Branches and commits
- When a task names a branch that does not exist (often `main`), use the repo's default branch: the branch the repo page opens on. It is not always `master` (for example it can be `development`).

## Answers
- An SSH clone command uses the host `metis.lti.cs.cmu.edu:2222`, whatever host the page shows: `git clone ssh://git@metis.lti.cs.cmu.edu:2222/<owner>/<repo>.git`.
- When an answer lists names with numbers (contributors and their commits, and so on), write each as the name, a colon and the number: `Susan Zhang: 70, Stephen Roller: 51, Peter Albert: 12`. Do not use dashes or words such as "commits" between them.

## Editing files
- "The project site's title" (or the site's title) is the `<title>` element in the repo's index.html. Edit index.html to change it; do not rename the project in Settings.
- To change a LICENSE (or any existing file), change only its content and keep the file's name and path exactly: LICENSE.txt stays LICENSE.txt. GitLab's "Apply a template" can rename the file to LICENSE; check the file name field before you commit, set it back if it changed, and after committing open the file at its original path to check it is still there.
- When you write a license's text, put each paragraph on one single line, with no line breaks inside it, so that GitLab shows each paragraph as one element. Separate paragraphs with one empty line. This applies to GitLab's own license templates too: they wrap paragraphs over several lines, so join those lines before committing.
- A LICENSE that already has the requested license text, but with its paragraphs wrapped over several lines, still has to be changed: rewrite it with each paragraph on one line and commit. A repo with no LICENSE file needs a new file named LICENSE.
- A Christopher Nolan movie list "after 2010" includes Inception (2010).
