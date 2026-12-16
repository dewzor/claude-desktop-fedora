Name:           claude-desktop-builder
Version:        1.0.6
Release:        1%{?dist}
Summary:        Builds and updates Claude Desktop for Fedora from the official upstream build

License:        MIT
URL:            https://github.com/dewzor/claude-desktop-fedora
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch
BuildRequires:  systemd-rpm-macros

# Everything build-official.sh needs, plus dnf to install what it produces.
Requires:       rpm-build
Requires:       binutils
Requires:       file
Requires:       xz
Requires:       curl
Requires:       gnupg2
Requires:       dnf

%description
Claude Desktop is proprietary and cannot be redistributed, so the application
itself is not in this package and never will be. This package ships the build
script instead.

It installs build-official.sh, a claude-desktop-update command and a systemd
timer. Once a day the timer asks Anthropic's signed apt index which Linux
build is current, checking the signature against Anthropic's pinned release
key. If that build is already installed it stops there and downloads
nothing. If a newer build has shipped, it fetches Anthropic's official .deb on
this machine, verifies its SHA256 against the signed index, repackages the
payload as an RPM and installs the result.

The result is the same package build-official.sh produces by hand. Nothing
proprietary is redistributed.

%prep
%setup -q

%build
# Nothing to compile.

%install
install -Dpm 0755 build-official.sh \
    %{buildroot}%{_libexecdir}/%{name}/build-official.sh
install -Dpm 0755 copr/claude-desktop-update \
    %{buildroot}%{_bindir}/claude-desktop-update
install -Dpm 0644 copr/claude-desktop-update.service \
    %{buildroot}%{_unitdir}/claude-desktop-update.service
install -Dpm 0644 copr/claude-desktop-update.timer \
    %{buildroot}%{_unitdir}/claude-desktop-update.timer
install -Dpm 0644 copr/claude-desktop-update.1 \
    %{buildroot}%{_mandir}/man1/claude-desktop-update.1
install -dm 0755 %{buildroot}%{_sharedstatedir}/%{name}

%check
# The package ships two shell scripts. Parse them; there is nothing to run.
bash -n build-official.sh
bash -n copr/claude-desktop-update

%post
%systemd_post claude-desktop-update.timer
if [ $1 -eq 1 ]; then
    systemctl daemon-reload >/dev/null 2>&1 || :
    systemctl enable --now claude-desktop-update.timer >/dev/null 2>&1 || :
fi

%preun
%systemd_preun claude-desktop-update.timer

%postun
%systemd_postun_with_restart claude-desktop-update.timer

%files
%license LICENSE-MIT
%doc README.md
%{_bindir}/claude-desktop-update
%dir %{_libexecdir}/%{name}
%{_libexecdir}/%{name}/build-official.sh
%{_unitdir}/claude-desktop-update.service
%{_unitdir}/claude-desktop-update.timer
%{_mandir}/man1/claude-desktop-update.1*
%dir %{_sharedstatedir}/%{name}

%changelog
* Wed Dec 16 2026 dewzor <16418668+dewzor@users.noreply.github.com> - 1.0.6-1
- Read Release with its detached Release.gpg when Anthropic's apt
  repository has no InRelease, so the daily update works again (#13, #14)

* Sun Nov 22 2026 dewzor <16418668+dewzor@users.noreply.github.com> - 1.0.5-1
- Package new files under /usr/share/ and stop with a list of paths to
  report if upstream adds files outside the known paths.

* Sat Nov 21 2026 dewzor <16418668+dewzor@users.noreply.github.com> - 1.0.4-1
- Package the pixmaps icon that Claude Desktop 6.28899.x ships, so the
  build and the daily update work again (#12)

* Thu Oct 22 2026 Anıl Sürmeli <126188687+anilsrml@users.noreply.github.com> - 1.0.3-1
- Run build-official.sh under C.UTF-8 so its checks pass in every locale;
  locales with Turkish-style i/I failed the Filename check and legacy CJK
  encodings crashed sort -V

* Fri Oct 16 2026 arcanistzed <arcanistzed@gmail.com> - 1.0.2-1
- Resolve and verify builds through Anthropic's signed apt repository
- Package the GNOME search provider, MIME types and ccd launcher link
- Refuse expired or revoked signing keys; build exactly the checked entry;
  rebuild once after upgrade; real reinstall for --force (maintainer)

* Fri Oct 16 2026 Henrik Berglund <16418668+dewzor@users.noreply.github.com> - 1.0.1-1
- Faster, lighter RPM payload compression (zstd level 3), from PR #5
- Updater runs at the lowest CPU and I/O priority

* Sat Aug 29 2026 Henrik Berglund <16418668+dewzor@users.noreply.github.com> - 1.0.0-1
- First release: build script, updater CLI and daily systemd timer
