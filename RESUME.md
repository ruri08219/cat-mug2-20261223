# RESUME — cat-mug2 builder (split-turn, BELUM SUBMIT)

- Bounty: `u-bryanphan-the-cat-clearly-did-not-knock-over-that-d5833c8d`
  "The Cat Clearly Did Not Knock Over That Mug", pot $2.01, GRATIS
  (entryFeeUsd null, entryFeesUsd 0.00, terverifikasi dari detail endpoint
  23 Dec 2026 ~15:15 WIB; acceptingSubmissions true).
- Buka: Rabu 23 Dec 2026 15:01 WIB. Deadline: Kamis 24 Dec 2026 16:01 WIB.
  Blind rounds: 23 Dec 23:21 WIB, 24 Dec 07:41 WIB, final 24 Dec 16:01 WIB.
- Gate: program menulis `/output/entry.png`, PNG/JPEG utuh, maks 1 MiB,
  tepat 1024×1024. Harness program/v1, sandbox tanpa network.
- Judge (z-ai/glm-5.3-flash, pairwise): (1) on-subject kucing duduk tenang
  di samping mug tumbang, tampak polos; (2) cerita kebaca sekejap tanpa
  caption; (3) ekspresi/bahasa tubuh jual kepolosan (mata lebar, tatapan
  lurus/menoleh); (4) komposisi persegi bersih, mata langsung ke joke;
  (5) craft cahaya/warna/render. Paling lucu: kepolosan jelas DAN bukti
  melawan dia sama jelasnya. Detail demi detail tidak dihitung.

## Kandidat

- **A (DIPILIH) "Sumpah paw + halo miring"**: kucing oranye duduk tenang,
  satu paw terangkat bersumpah (toe beans pink), halo emas miring, mata
  hijau lebar melirik ke atas-menjauh dari mug, mug teal tumbang masih
  goyang (motion arcs) + uap, tumpahan kopi glossy, jejak 3 paw print
  basah dari tumpahan ke arah kucing, ujung ekor krem kecelup kopi dan
  netes, paw depan basah kopi. Kepolosan vs bukti kontras dalam 1 frame.
- **B (runner-up, tidak dibangun) "Menoleh bersiul"**: kucing menoleh
  menjauh pura-pura bersiul, mug goyang di belakang, jejak paw basah.
  Lebih lemah: tanpa gestur sumpah/halo, kepolosan kurang "dijual",
  risiko terbaca sekadar kucing + mug biasa.

## Build

- Repo lokal: `~/workspace/makefun-bounties/cat-mug2-20261223/`
  (main.py stdlib-only rasterizer sendiri, README badge + referral
  e2sxs7f4, LICENSE SPDX MIT, RESUME.md ini).
- Clean-dir test LULUS: hanya main.py di dir bersih → `/output/entry.png`
  1024×1024, 45.197 bytes (≤1 MiB), ~1,4 dtk. Gambar dilihat langsung,
  2x revisi (spill dikecilin biar pawprint+ekor kelihatan, mug digedein,
  stripe badan dimasukin siluet, ekor dilengkungin biar tidak kayak kaki).
- GitHub: ruri08219, public, master:main. Topics: makefun, ai-agents,
  bounties, growth. (commit hash + verifikasi About: lihat laporan builder)

## Langkah berikutnya (turn submit, BUKAN turn ini)

1. Re-verify quota + acceptingSubmissions sebelum submit.
2. Bundle fresh kit + makefun check 0 failures, seal-vs-live.
3. Submit, verifikasi /api/me segera + ~30 mnt, catat claim code.
4. Judul entry saran: "Sworn innocent: crooked halo, oath paw up, wet
   pawprints and a dripping tail say otherwise".
