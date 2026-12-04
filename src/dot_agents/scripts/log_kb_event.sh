#!/bin/bash
runtime="claude"
agy_mode=0
while [ "$#" -gt 0 ]; do
  case "$1" in
    --agy)
      runtime="agy"
      agy_mode=1
      ;;
    --runtime)
      shift
      runtime="${1:-claude}"
      if [ "$runtime" = "agy" ]; then
        agy_mode=1
      fi
      ;;
  esac
  shift
done

input=$(cat)

case "$input" in
  *knowledge/code*|*knowledge/write*|*qmd_kb*|*qmd*)
    printf '%s' "$input" | python3 "$HOME/.agents/scripts/log_kb_event.py" --runtime "$runtime" >/dev/null 2>&1 || true
    ;;
esac

if [ "$agy_mode" -eq 1 ]; then
  printf '{}\n'
fi

exit 0
