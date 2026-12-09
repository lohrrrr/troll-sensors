PREFIX ?= /usr/local
BINDIR ?= $(PREFIX)/bin
SCRIPT = sensors-ng

.PHONY: install uninstall

install:
	cp $(SCRIPT).py $(SCRIPT)
	install -Dm755 $(SCRIPT) $(DESTDIR)$(BINDIR)/$(SCRIPT)
	@echo "Установлено в $(DESTDIR)$(BINDIR)/$(SCRIPT)"

uninstall:
	rm -f $(DESTDIR)$(BINDIR)/$(SCRIPT)
	@echo "Удалено из $(DESTDIR)$(BINDIR)/$(SCRIPT)"
