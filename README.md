# Sistema de Chat com Deteção de Dados Pessoais (GDPR)

**Autor:** Jorge Santos  
**Turma:** PI0925  
**Linguagem:** Python 3

## 1. Objetivo

Desenvolver um chat de texto multiusuário em que vários clientes comunicam através de um servidor. O servidor utiliza expressões regulares (regex) para procurar possíveis dados pessoais e bloqueia mensagens que contenham esses dados.

## 2. Ficheiros

- `servidor.py` — aceita ligações, gere os clientes, analisa mensagens e distribui mensagens públicas e privadas.
- `cliente.py` — permite ligar ao servidor, enviar mensagens e receber mensagens de outros utilizadores.
- `servidor.log` — é criado automaticamente e regista ligações, desligamentos, erros e bloqueios. O texto das mensagens bloqueadas não é guardado.

## 3. Requisitos

- Python 3 instalado.
- Não são necessárias bibliotecas externas. São utilizados módulos incluídos no Python: `socket`, `threading`, `re` e `logging`.

## 4. Como executar

Abre dois terminais na pasta do projeto.

### Terminal 1 — servidor

```bash
python servidor.py
```

O servidor fica à espera de ligações na porta `5000`.

### Terminal 2 — primeiro cliente

```bash
python cliente.py
```

Introduz um nome quando for pedido. Abre mais terminais e executa novamente `python cliente.py` para ligar outros utilizadores.

Para sair do chat, escreve `exit`.

## 5. Comandos do chat

- Mensagem pública: escreve normalmente, por exemplo `Olá a todos!`.
- Mensagem privada: escreve `/msg nome mensagem`. Exemplo: `/msg Ana Olá, Ana!`.
- Sair: escreve `exit`.

As mensagens privadas também passam pela deteção de dados pessoais.

## 6. Testes sugeridos

1. Liga dois ou mais clientes.
2. Envia uma mensagem normal, por exemplo: `Olá a todos!`. Deve chegar aos outros clientes.
3. Envia uma mensagem com um e-mail fictício, por exemplo: `O meu email é exemplo@teste.pt`. O servidor deve bloquear a mensagem e avisar apenas quem a enviou.
4. Experimenta um número de telefone fictício no formato português.
5. Envia uma mensagem privada com `/msg nome Olá!` e confirma que só o destinatário e o remetente a recebem.
6. Escreve `exit` num cliente e confirma que os restantes recebem a notificação de saída.
7. Confirma que o servidor apresenta os registos no terminal e cria `servidor.log`.

**Usa apenas dados fictícios nos testes. Não coloques dados pessoais reais no chat.**

## 7. Como funciona

1. O servidor cria um socket e fica à espera de ligações.
2. Quando um cliente se liga, o servidor cria uma thread para tratar esse cliente.
3. O cliente envia o seu nome e pode começar a escrever mensagens.
4. Cada mensagem é analisada pela função `detetar_dados_pessoais()`.
5. Se forem encontrados padrões de dados pessoais, a mensagem é bloqueada e o cliente recebe um alerta.
6. Se não forem encontrados esses padrões, a mensagem é enviada aos restantes clientes.
7. O comando `/msg` permite enviar uma mensagem privada a um utilizador ligado.
8. Quando alguém escreve `exit` ou perde a ligação, o servidor remove o cliente e informa os restantes.

## 8. Deteção de dados pessoais

O projeto procura os seguintes padrões:

- E-mails.
- Números de telefone portugueses.
- Endereços IPv4.
- Datas no formato dia/mês/ano ou dia-mês-ano.
- Possíveis nomes completos, através de uma regra simples que procura duas ou mais palavras iniciadas por maiúscula.

A deteção por regex é aproximada. Pode não identificar todos os dados pessoais e pode identificar texto normal como se fosse um nome. A deteção de cartões de crédito não foi incluída porque o enunciado indica essa deteção como opcional.

## 9. Privacidade e limitações

- As mensagens bloqueadas não são retransmitidas.
- O ficheiro de registo guarda o utilizador e os tipos de deteção, mas não guarda o texto da mensagem bloqueada.
- O programa não guarda o histórico das conversas.
- Esta implementação é um projeto académico e não garante, por si só, conformidade legal completa com o GDPR.
- A comunicação usa sockets TCP sem encriptação. Deve ser usada apenas numa rede de teste e com mensagens fictícias.
- A deteção de nomes é heurística e precisa de ser melhorada para utilização real.

## 10. Comunicação entre computadores

Por defeito, o cliente liga-se a `127.0.0.1`, ou seja, ao próprio computador. Para ligar clientes de outros computadores na mesma rede, altera a variável `HOST` em `cliente.py` para o endereço IPv4 do computador onde o servidor está a correr. O servidor já está configurado para aceitar ligações de rede através de `0.0.0.0`.

Pode ser necessário permitir a porta TCP `5000` na firewall. Não exponhas este servidor diretamente à Internet.

## 11. Autor

**Jorge Santos — PI0925**
