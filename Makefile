compile:
	pipx uninstall shipju && pipx install --force . || pipx install --force .

install:
	pipx install --force .
