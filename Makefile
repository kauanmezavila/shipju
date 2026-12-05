compile:
	pipx uninstall shipju && pipx install --force . || pipx install --force .

install:
	pipx install --force .

sanitize:
	cp -a ~/.local/share/pipx/venvs/shipju ~/.local/share/pipx/venvs/shipju.backup && rm -rf ~/.local/share/pipx/venvs/shipju && rm -f ~/.local/bin/shipju && echo "[ \033[32mOK\033[37m ] Sanitized\033[0m" || echo "[ \033[32mOK\033[0m ] Already sanitized"