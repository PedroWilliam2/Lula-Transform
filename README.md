# Lula Transform
App que transforma qualquer imagem no Lula.

### Como funciona:

O código já puxa uma imagem `lula.jpg`, adicionada por mim.

Você pode inserir uma imagem, que será a imagem selecionada.

O código percorre essa imagem pixel por pixel e junta os pixels visualmente idênticos.

Exemplo: a imagem selecionada tinha 10 pixels `rgb(222, 30, 0)` e 20 pixels `rgb(176, 25, 2)`. Como as cores são muito parecidas, o código calcula a média entre elas, resultando em 30 pixels de uma nova cor.

Com essas médias, o código percorre os pixels da imagem do Lula, priorizando o recorte do próprio Lula. Assim, ele pode pegar pixels mais parecidos com a cor da pele, por exemplo, em vez de pixels da parede.

Dessa forma, os pixels do Lula são substituídos pelos pixels mais parecidos da imagem selecionada.

### Como rodar

Clona o projeto (ou baixa o ZIP mesmo):

```bash
git clone https://github.com/PedroWilliam2/Lula-Transform/
cd Lula-Transform
```

Instala as dependências:

```bash
pip install -r requirements.txt
```

Ou instala direto sem o arquivo:

```bash
pip install numpy pillow customtkinter
```

Roda o app:

```bash
python main.py
```

*(No Linux, se `python` não existir, usa `python3 main.py` e `pip3`.)*

### Exemplo:

![Exemplo](./exemplo1.png)

## Aviso

Não é um projeto que prioriza politica eu só vi um video sobre o [obamify](https://github.com/Spu7Nix/obamify) (criado pelo Spu7Nix) e quis fazer um do Lula que é o presidente do Brasil que é o meu país.Eu não copiei o codigo do Spu7Nix (a n ser a ideia) até porque o dele é umas 10 bilhoes de vezes mais complexo usa rust e webassembly etc... o meu é só um projeto de fim de semana mas me diverti fazendo.
