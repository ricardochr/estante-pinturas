set -e
mkdir -p /tmp/vpdf && cd /tmp/vpdf
B=https://old.acrylicosvallejo.com/wp-content/uploads
for u in 2024/03/CC329-R00-Model-Color-NewIC.pdf 2025/12/CC340-R00-Model-Air-2026.pdf 2024/02/CC266-Game_Color-NewIC.pdf 2025/09/CC298-Game_Air.pdf 2021/09/CC064-MechaColor-Rev03-baja.pdf 2021/09/CC069-Metal_Color-Rev04-baja.pdf 2021/09/CC095-Model_Wash-Rev17-baja.pdf 2021/09/CC063-Hobby_Paint-Rev02-baja.pdf 2021/09/CC081-Premium_Color-Rev08-baja.pdf 2026/06/CC339-True_Metallic_Metal.pdf 2025/10/Catalogo_2026-R02.pdf; do
  curl -sSL -A "Mozilla/5.0" -o "$(basename $u)" "$B/$u" && ls -la "$(basename $u)"
done
