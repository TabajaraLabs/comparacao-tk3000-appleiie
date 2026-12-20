# ROMs do TK3000 //e

Dumps das memórias da placa do TK3000 //e (Microdigital), usados na análise em `docs/`.

| Arquivo | Tamanho | Posição | Conteúdo |
|---|---:|---|---|
| `tk3000.f4f6` | 16 KB | UF4 | ROM do sistema (equivalente às duas ROMs de 8 KB CD e EF do IIe Enhanced) |
| `tk3000.f7` | 8 KB | UF7 | ROM de caracteres (27C64) |
| `tk3000.e13` | 8 KB | UE13 | Firmware do Z80 do teclado (27C128, só 8 KB usados) |
| `342-0132-c.e12` | 2 KB | E12 | ROM de caracteres da Apple |
| `341-0027-a.p5` | 256 B | P5 | PROM do Disk II (P5) |
| `341-0028-a.rom` | 256 B | | PROM do Disk II (P6A); difere em 186 bytes da cópia da Árvore do Conhecimento |
| `sc01a.bin` | 512 B | | Função ainda não identificada |

SHA‑1:

```
d4181c9f046aafc3fb326b381baac809d9e38d16  341-0027-a.p5
bc39fbd5b9a8d2287ac5d0a42e639fc4d3c2f9d4  341-0028-a.rom
12a2e718f5f4acd69b6c33a45a4a940b1440a481  342-0132-c.e12
1d6da90b1807a01b5e186ef08476119a862b5e6d  sc01a.bin
6a127f1458f43a00199d3dde94569b8928f05a53  tk3000.e13
f163e5753c18ff0e812a448e8da406f102600edf  tk3000.f4f6
a7922e2137f95271011042441d80466fba7bb828  tk3000.f7
```
