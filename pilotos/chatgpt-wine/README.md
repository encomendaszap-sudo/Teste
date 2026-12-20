# Piloto: ChatGPT Desktop no Wine

Teste experimental do aplicativo oficial para Windows em Linux x86-64, sem iniciar Windows, VM, VPS ou desktop no host. O contêiner usa Wine e uma tela virtual. O objetivo inicial é detectar a abertura de uma janela; não é uma instalação de produção, não testa login nem disponibiliza acesso ao host ou à rede.

O fluxo oficial para Windows usa um pacote MSIX. Este piloto verifica o pacote e tenta executar o binário original sem modificar os arquivos ou copiar credenciais. O Wine não tem suporte oficial da OpenAI para este produto. A falta de registro MSIX ou de APIs do Windows pode impedir a abertura. Não retire o isolamento do Docker nem desative proteções do aplicativo para fazer o teste passar.

## Rodar localmente

1. Obtenha o pacote x64 **26.1021.3705.0** listado no [manifesto do WinGet](https://github.com/microsoft/winget-pkgs/blob/master/manifests/o/OpenAI/ChatGPT/26.1021.3705.0/OpenAI.ChatGPT.installer.yaml). Salve como `ChatGPT-x64.msix` nesta pasta (não adicione ao Git).
2. Rode `docker compose config --quiet` e `docker compose run --rm --build teste`. O build baixa dependências do Debian; a execução não tem rede nem portas abertas.
3. O teste só passa se uma janela com título ChatGPT aparecer em até 45 segundos. Mesmo com isso, será necessário um teste separado do login oficial antes de considerar o app funcional.

Se o servidor oficial retornar 403, não use mirrors: obtenha o pacote oficial em uma máquina que consiga baixá-lo ou atualize versão e checksum juntos com base no manifesto correspondente.

Referências: [Windows oficial](https://learn.chatgpt.com/docs/windows/windows-app) e [WineHQ](https://www.winehq.org/about).
