# comparacao-tk3000-appleiie

**Tabajara Labs** · TK3000 //e (Microdigital, 1986) comparado ao Apple IIe Enhanced: ROMs, hardware, teclado inteligente com Z80 e adaptadoras para usar a MMU e a IOU do Apple IIe no TK3000.

> Tudo aqui é estudo. As adaptadoras estão **desenhadas mas NÃO foram testadas em placa** e a placa **não está roteada**.

## Conteúdo

| Pasta | O que tem |
|---|---|
| `docs/Comparacao_ROM_TK3000_vs_IIe_Enhanced_v1.01.pdf` | Comparação das ROMs do TK3000 com as do Apple IIe Enhanced (inclui o caso do MouseText) |
| `docs/Analise_Hardware_TK3000_v1.03.pdf` | Análise completa do esquema: blocos, diferenças de pinagem da MMU/IOU, subsistema do Z80 (teclado), vídeo PAL-M, slots, quadro de diferenças e a ideia do adaptador USB |
| `z80/` | Listagem desmontada da ROM do Z80 do teclado (`tk3000.e13`, 8 KB) |
| `roms/tk3000/` | Dumps das ROMs da placa do TK3000 //e (ver `roms/README.md`) |
| `adaptadoras/` | PDFs do esquema e da placa das adaptadoras **MMU** e **IOU** (plugue DIP‑40 no soquete do TK3000, soquete DIP‑40 para o chip do Apple IIe) e as tabelas de pinos em `LEIA-ME_v1.02.pdf`. Os arquivos KiCad não são publicados aqui |

## Resumo do que se descobriu

- O TK3000 //e é um clone do Apple IIe Enhanced com **MMU e IOU próprios** (GND no pino 20, +5 V no 40), **ROM de 16 KB** e um **Z80A** que varre o teclado: mapas QWERTY/Dvorak, modo acentuado, macros.
- A MMU do TK3000 tem um único ROMEN; a MMU da Apple tem dois (pinos 19 e 20). A adaptadora junta os dois com um AND (74HC08).
- O Z80 usa o barramento de endereços como saída de dados (`OUT (C),A`) e entrega o código da tecla ao IOU por KSTRB/AKD.
- Em aberto: função do pino 2 do IOU e do pino 37 da MMU, protocolo de carga de macros, polaridade do sinal GR. Ver seção 11 da análise.

## Adaptadoras

Esquema e placa (KiCad 10) de duas adaptadoras, uma para a MMU e outra para a IOU. ERC sem erros; DRC sem violações, com as trilhas ainda por rotear. A tabela completa de pinos e as ressalvas estão em `adaptadoras/LEIA-ME_v1.02.pdf`.

## Fontes

- Esquema redesenhado do TK3000 em KiCad, de Clemar Folly Jr.
- Diagrama de blocos original da Microdigital.
- Projeto *MMU e IOU em CPLD* (pinagem da MMU/IOU da Apple).
- Emulador do TK3000 de Fábio Belavenuto (FBLabs).

Licenças: ver `LICENSE` e `LICENSE_NOTA.md`.

## Licença

Conteúdo original sob **CC BY‑NC 4.0**: uso livre, inclusive em outros projetos, **desde que citada a origem (Tabajara Labs)** e **sem fins comerciais**. Detalhes em [`LICENCA.md`](LICENCA.md); texto legal em `LICENSE`. Material de terceiros mantém as licenças originais.
