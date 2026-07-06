cd ~
git clone https://github.com/yourlogo/yourlogo-contributor
cd yourlogo-contributor
git clone https://github.com/yourlogo/contributions-John
cd contributions-John
git checkout -b task-contribution
cp -r our_tasks/template-task contributions-John/contributor_tasks
ls contributions-John/contributor_tasks
ls contributions-John/contributor_tasks/template-task
mc
grep -lyr John
find . -type f -exec sed -i 's/John/John/g' {} +
uv run tb run --agent oracle --task-id template-task --dataset-path contributions-John/contributor_tasks
curl -LsSf https://astral.sh/uv/install.sh | sh
source $HOME/.local/bin/env
ls -l ~/.local/bin
uv run tb run --agent oracle --task-id template-task --dataset-path contributions-John/contributor_tasks
cd yourlogo-contributor/
groups
uv run tb run --agent oracle --task-id template-task --dataset-path contributions-John/contributor_tasks
OPENAI_API_KEY=sk-11111 uv run tb run --agent terminus-2 --model openai/gpt-5 --task-id template-task --dataset-path contributions-John/contributor_tasks
gh pr create --base review --title "I ran Oracle + NOP"
exit
