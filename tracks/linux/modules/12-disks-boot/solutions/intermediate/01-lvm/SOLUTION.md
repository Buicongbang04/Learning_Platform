# Lời giải: LVM: đĩa co giãn được

| Nhiệm vụ | Một cách làm | Cách khác cũng đạt |
| --- | --- | --- |
| Dựng volume | `pvcreate`, `vgcreate`, `lvcreate -n anh -L 300M` | `vgcreate` lo luôn `pvcreate` |
| Gắn volume | `mkfs.ext4 /dev/kho/anh`, `fstab`, `mount -a` | `UUID=…` |
| Nới rộng | `lvextend -r -L +200M` | `lvextend` rồi `resize2fs` |
| Thêm đĩa | `vgextend kho /dev/vdc`, `lvextend -r` | `-l +100%FREE` |
| Cứu tệp | gắn snapshot chỉ đọc, `cp -a`, `lvremove` |  |

## Chỗ hay sai

- **Nới volume mà quên nới filesystem.** `lvs` thấy rộng ra, `df` thì không. Luôn dùng `-r`.
- **`-L 200M` thay cho `-L +200M`.** Bạn đang yêu cầu **thu nhỏ** xuống 200 MB. `lvextend` từ chối. `lvresize` thì chỉ hỏi một câu `[y/n]`: trả lời y là mất dữ liệu.
- **`lvconvert --merge` khi chỉ cần một tệp.** Cả volume quay về lúc chụp.
