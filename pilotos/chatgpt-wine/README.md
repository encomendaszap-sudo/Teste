# Piloto: ChatGPT Desktop no Wine

Teste experimental do aplicativo oficial para Windows em Linux x86-64, sem iniciar Windows, VM, VPS ou desktop no host. O contêiner usa Wine e uma tela virtual. O objetivo inicial é detectar a abertura de uma janela; não é uma instalação de produção, não testa login nem disponibiliza acesso ao host ou à rede.

O fluxo oficial para Windows usa um pacote MSIX. Este piloto verifica o pacote e tenta executar o binário original sem modificar os arquivos ou copiar credenciais. O Wine não tem suporte oficial da OpenAI para este produto. A falta de registro MSIX ou de APIs do Windows pode impedir a abertura. Não retire o isolamento do Docker nem desative proteções do aplicativo para fazer o teste passar.

## Rodar localmente

1. Obtenha o pacote x64 **26.1021.3705.0** listado no [manifesto do WinGet](https://github.com/microsoft/winget-pkgs/blob/master/manifests/o/OpenAI/ChatGPT/26.1021.3705.0/OpenAI.ChatGPT.installer.yaml). Salve como `ChatGPT-x64.msix` nesta pasta (não adicione ao Git).
2. Rode `docker compose config --quiet` e `docker compose run --rm --build teste`. O build baixa dependências do Debian; a execução não tem rede nem portas abertas.
3. O teste só passa se uma janela com título ChatGPT aparecer em até 45 segundos. Mesmo com isso, será necessário um teste separado do login oficial antes de considerar o app funcional.

Se o servidor oficial retornar 403, não use mirrors: obtenha o pacote oficial em uma máquina que consiga baixá-lo ou atualize versão e checksum juntos com base no manifesto correspondente.

Referências: [Windows oficial](https://learn.chatgpt.com/docs/windows/windows-app) e [WineHQ](https://www.winehq.org/about).

## Interface visual leve (opcional)

O Openbox roda dentro da tela virtual Xvfb, sem instalar um desktop no host. Para verificar só a interface, sem baixar o MSIX:

1. Execute como usuário não root: `export PILOT_UID="$(id -u)" PILOT_GID="$(id -g)"`.
2. Crie uma senha VNC exclusiva localmente, sem enviá-la ao Git: `(umask 077; python3 -c 'import secrets; print(secrets.token_hex(4))' > .vnc-password)`. Não reutilize a senha de outra conta.
3. Rode `docker compose build teste` e `docker compose --profile visual up -d visual`.
4. Abra `http://127.0.0.1:16080/` no próprio host. De outro dispositivo, use um túnel SSH (`ssh -N -L 16080:127.0.0.1:16080 usuario@host`) e abra o mesmo endereço no seu navegador. Use a senha do arquivo local.
5. Encerre com `docker compose --profile visual stop visual`. O painel visual mostra um terminal de teste, não o ChatGPT; a prova de abertura do app continua no serviço isolado `teste`.

### Domínio `chatgpt.dotas.site`

Se usar Cloudflare Tunnel, só adicione a rota HTTP para `http://127.0.0.1:16080` depois de criar Cloudflare Access para o endereço, com política restrita a usuários autorizados. O conector deve estar no mesmo host do piloto. Teste de fora, sem sessão, que aparece a autenticação e que a tela não fica pública. A porta VNC não é publicada.
