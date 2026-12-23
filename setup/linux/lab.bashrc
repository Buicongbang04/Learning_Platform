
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
  builtin printf '%s\0' history "$(HISTTIMEFORMAT= builtin history 100)" ""
  for __lab_name in "${!BASH_ALIASES[@]}"; do
    builtin printf '%s\0' alias "$__lab_name" "${BASH_ALIASES[$__lab_name]}"
  done
}

__lab() (
  __lab_reply=/run/lab/replies/$BASHPID-$SRANDOM
  builtin trap '/bin/rm -f "$__lab_reply"' EXIT
  builtin trap 'builtin exit 130' INT
  /usr/bin/mkfifo "$__lab_reply"
  { { __lab_state "$1"; builtin printf '%s\0' end "${__lab_reply##*/}" ""; } 2> /dev/null | /usr/bin/base64 -w0; builtin echo; } > /run/lab/request
  /bin/cat "$__lab_reply"
)

task() { __lab task; }
check() { __lab check; }
hint() { __lab hint; }
redo() { __lab redo; }
skip() { __lab skip; }
quit() { __lab quit; }

HISTIGNORE='task:check:hint:redo:skip:quit:task :check :hint :redo :skip :quit '
PROMPT_COMMAND+=('builtin printf "\e]133;A\a"')
