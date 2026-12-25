# Powerball: mode marker plus skills/playbooks/principles actually read this session
pb=""
if [ "$style" = "powerball" ]; then
  pb_used=""
  usage=~/.claude/skills/yesh-router/scripts/powerball
  [ -n "$transcript" ] && [ -x "$usage" ] && pb_used=$("$usage" status "$transcript" 2>/dev/null)
  pb="${sep}${YELLOW}pb●${RESET}${pb_used:+ ${pb_used}}"
fi
