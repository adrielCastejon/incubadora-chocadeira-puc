# Incubadora-chocadeira

Protótipo de incubadora com modelo para impressão 3D e firmware de microcontrolador.

## Onde está cada parte

| Pasta | O que tem |
| --- | --- |
| [microcontrolador](microcontrolador/) | Firmware em MicroPython para Raspberry Pi Pico W, teste de bancada e servidor de log |
| [modelo-3d](modelo-3d/) | Modelo Blender e um STL por peça, para impressão |
| [documentacao](documentacao/) | Relatório e esquemático eletrônico. Entram depois |

## Microcontrolador

A placa é um Raspberry Pi Pico W com MicroPython.

O código que sobe na placa está em `microcontrolador/src/`. No sistema de arquivos da placa esse conteúdo fica na raiz: `boot.py` e `main.py` soltos, junto com `config.py`, `.env`, `infrastructure/` e `domains/`. Não crie uma pasta `src` na placa. O MicroPython só executa sozinho `/boot.py` e `/main.py`.

`src/env.example` é o modelo dos pinos e da rede. Copie para `.env` na raiz da placa e preencha lá. O `.env` fica só na placa e não entra neste repositório.

`microcontrolador/tools/teste_bancada.py` roda no computador, pelo Thonny, com a placa conectada. Não copie esse arquivo para a placa.

`microcontrolador/servidor/servidor.py` roda no computador, na mesma rede do Pico, e recebe o log:

```bash
python3 servidor.py
```

Os testes do firmware rodam no computador, a partir de `microcontrolador/`:

```bash
python3 -m unittest discover -s tests
```

## Modelo 3D

`modelo-3d/incubadora-v3.blend` é o modelo completo.

`modelo-3d/incubadora-v3-encaixe.blend` é o mesmo corpo separado em peças que se encaixam.

`modelo-3d/stl/` tem um arquivo por peça para a impressora:

- `base.stl`
- `parede_frente.stl`
- `parede_tras.stl`
- `parede_esquerda.stl`
- `parede_direita.stl`
- `divisoria.stl`
- `tampa.stl`

Abra os `.blend` no Blender 5.3 ou mais novo. Versões antigas não leem esse arquivo.
