Apply fixes to each of the following tasks by simply modifying prompts (probably in SKILLS, unless it is general enough to be in the agent prompt). Reran the tasks to get a success after the fixes. Before creating the fixes, consult gitlab186_analysis.md summary to understand why each changes is needed and done.

Task 46, tell the agent to sort when asked for Most recent

Task 103, 106, 339, 340, 343, tell the agent to have slash after `issues` in the url, before the parameters

Task 170, 172, tell the agent that contributed repos include user's own repos

Task 293-297, tell the agent to use metis.lti.cs.cmu.edu:2222 in the final answer

Task 317, tell the agent to use colon : instead of em dashes for listing the answer

Task 398, tell the agent that source repos does not include forked repos

Task 411, tell the agent to not rename the license file. Keep its name, change only the content.

Task 414, 736, tell the agent that paragraph content in the license should not be wrapped, keep it in one line, so that gitlab will render it as a single element.

Task 443, 444, 445, tell the agent that site title refers to title in index.html, not the project title.

Task 481-485, tell the agent that dotfiles is the intended repo for inviting guests, not dots

Task 558, tell the agent Inception is also included in Nolan's movie after 2010

Task 661-663, tell the agent to go to source repo (convexegg/chatgpt) when only ChatGPT is said, instead a own's fork. Apply also for aem-hacker and metaseq

Task 784, 786, if no `main` branch is found, use the default branch, which may differ from `master`


