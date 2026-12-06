#!/bin/sh
status=0
for name in "$@"; do
    eval "value=\${$name-}"
    case $value in
        -*|*[!A-Za-z0-9._/-]*)
            echo "$name chỉ được gồm chữ, số và . _ / - (không bắt đầu bằng -), nhận: '$value'" >&2
            status=2
            ;;
    esac
done
exit $status
