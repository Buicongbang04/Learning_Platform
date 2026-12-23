
__lab_state() {
  local __lab_name
  builtin printf '%s\0' command "$1" "" cwd "$(builtin pwd -P 2> /dev/null || builtin printf %s "$PWD")" ""
  while IFS= builtin read -r __lab_name; do
    [[ $__lab_name == __lab* ]] || builtin printf '%s\0' var "$__lab_name" "${!__lab_name-}"
  done < <(builtin compgen -v)
  while IFS= builtin read -r __lab_name; do
    [[ $__lab_name == __lab* ]] || builtin printf '%s\0' env "$__lab_name" "${!__lab_name-}"
  done < <(builtin compgen -e)
  while IFS= builtin read -r __lab_name; do
    [[ $__lab_name == __lab* ]] || builtin printf '%s\0' function "$__lab_name" ""
  done < <(builtin compgen -A function)
  builtin printf '%s\0' jobs "$__lab_jobs" ""
  builtin printf '%s\0' history "$(HISTTIMEFORMAT= builtin history 100)" ""
  for __lab_name in "${!BASH_ALIASES[@]}"; do
    builtin printf '%s\0' alias "$__lab_name" "${BASH_ALIASES[$__lab_name]}"
  done
}

__lab() (
  if ! [ -p /run/lab/request ]; then
    builtin echo "Phòng tập chưa sẵn sàng. Máy đang khởi động thì chờ một lát; muốn thoát hẳn thì bấm Ctrl-] ba lần."
    builtin exit 1
  fi
  __lab_jobs=$2
  __lab_reply=/run/lab/replies/$BASHPID-$SRANDOM
  builtin trap '/bin/rm -f "$__lab_reply"' EXIT
  builtin trap 'builtin exit 130' INT
  /usr/bin/mkfifo "$__lab_reply"
  { { __lab_state "$1"; builtin printf '%s\0' end "${__lab_reply##*/}" ""; } 2> /dev/null | /usr/bin/base64 -w0; builtin echo; } > /run/lab/request
  /bin/cat "$__lab_reply"
)

task() { __lab task "$(builtin jobs -l)"; }
check() { __lab check "$(builtin jobs -l)"; }
hint() { __lab hint "$(builtin jobs -l)"; }
redo() { __lab redo "$(builtin jobs -l)"; }
skip() { __lab skip "$(builtin jobs -l)"; }
quit() { __lab quit "$(builtin jobs -l)"; }

HISTIGNORE='task:check:hint:redo:skip:quit:task :check :hint :redo :skip :quit '
PROMPT_COMMAND+=('builtin printf "\e]133;A\a"')
