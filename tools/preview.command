#!/bin/zsh
# Double-click in Finder to start or reopen the local lesson preview.
cd "${0:A:h}/.." || exit 1
url='http://127.0.0.1:8765/'

lesson_preview_ready() {
  curl --silent --fail --max-time 2 --noproxy '*' "$url" | grep -q 'lesson-reload:'
}

if lesson_preview_ready; then
  open "$url"
  exit 0
fi

for interpreter in .venv/bin/python3 python3 /opt/miniconda3/bin/python3 /opt/homebrew/bin/python3; do
  if "$interpreter" -c 'import markdown_it, pygments' 2>/dev/null; then
    (
      for attempt in {1..30}; do
        if lesson_preview_ready; then
          open "$url"
          exit 0
        fi
        sleep 0.2
      done
    ) &
    echo '保留这个窗口即可自动刷新。按 Control+C 停止预览。'
    exec "$interpreter" tools/preview_lesson.py --serve
  fi
done

echo "缺少预览依赖。请在项目的 Python 环境中运行 python3 -m pip install markdown-it-py Pygments"
exit 1
