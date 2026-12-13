#!/usr/bin/env bash
set -euo pipefail

report=static-analysis.md
if [[ ! -f $report ]]; then
  {
    echo '# ОКТ · Результаты проверок'
    echo
    printf 'Коммит `%s` · [Запуск №%s](%s/%s/actions/runs/%s)\n\n' \
      "$GITHUB_SHA" "$GITHUB_RUN_NUMBER" "$GITHUB_SERVER_URL" "$GITHUB_REPOSITORY" "$GITHUB_RUN_ID"
    python --version
  } > "$report"
fi

printf '\n## `%s`\n\n```text\n' "$*" >> "$report"
status=0
"$@" 2>&1 | tee -a "$report" || status=$?
printf '\n```\n\nКод возврата **%d**\n' "$status" >> "$report"
exit "$status"
