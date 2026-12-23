
__lab_state() {
  local __lab_name
  builtin printf '%s\0' command "$1" "" cwd "$PWD" ""
  while builtin read -r __lab_name; do
    [[ $__lab_name == __lab* ]] || builtin printf '%s\0' var "$__lab_name" "${!__lab_name-}"
  done < <(builtin compgen -v)
  while builtin read -r __lab_name; do
    [[ $__lab_name == __lab* ]] || builtin printf '%s\0' env "$__lab_name" "${!__lab_name-}"
  done < <(builtin compgen -e)
  while builtin read -r __lab_name; do
    [[ $__lab_name == __lab* ]] || builtin printf '%s\0' function "$__lab_name" ""
  done < <(builtin compgen -A function)
  for __lab_name in "${!BASH_ALIASES[@]}"; do
    builtin printf '%s\0' alias "$__lab_name" "${BASH_ALIASES[$__lab_name]}"
  done
}

__lab() {
  { __lab_state "$1" 2> /dev/null | /usr/bin/base64 -w0; builtin echo; } > /run/lab/request
  /bin/cat /run/lab/reply
}

task() { __lab task; }
check() { __lab check; }
hint() { __lab hint; }
redo() { __lab redo; }
skip() { __lab skip; }
quit() { __lab quit; }

PROMPT_COMMAND+=('builtin printf "\e]133;A\a"')
