Name:           espanso
Version:        2.3.0
Release:        2%{?dist}
Summary:        A privacy-first, cross-platform text expander (Wayland build)

License:        GPLv3
URL:            https://espanso.org
Source0:        https://github.com/espanso/espanso/archive/refs/tags/v%{version}.tar.gz

BuildRequires:  make
BuildRequires:  gcc-c++
BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  wl-clipboard
BuildRequires:  libxkbcommon-devel
BuildRequires:  dbus-devel
BuildRequires:  wxGTK-devel
BuildRequires:  systemd-rpm-macros

Requires:       wl-clipboard
Requires:       libxkbcommon
Requires:       dbus
Requires:       wxGTK

%description
Espanso is a privacy-first, cross-platform text expander written in Rust.
This package is compiled explicitly with Wayland support.

%prep
%setup -q

%build
export CARGO_HOME="$PWD/.cargo"
cargo build -p espanso --release --no-default-features --features modulo,vendored-tls,wayland

%install
# 1. Install binary
install -d %{buildroot}%{_bindir}
install -m 0755 target/release/espanso %{buildroot}%{_bindir}/espanso

# 2. Create the default skeleton configuration files
install -d %{buildroot}%{_datadir}/espanso/skel/config
install -d %{buildroot}%{_datadir}/espanso/skel/match

cat <<EOF > %{buildroot}%{_datadir}/espanso/skel/config/default.yml
# Espanso Configuration File
# For a complete guide, visit: https://espanso.org/docs/configuration/
EOF

cat <<EOF > %{buildroot}%{_datadir}/espanso/skel/match/base.yml
# Espanso Match File
# For a complete guide, visit: https://espanso.org/docs/matches/

matches:
  # Simple text replacement
  - trigger: ":espanso"
    replace: "Hi there!"

  # Print the current date
  - trigger: ":date"
    replace: "{{mydate}}"
    vars:
      - name: mydate
        type: date
        params:
          format: "%m/%d/%Y"
EOF

# 3. Generate the systemd user service file
install -d %{buildroot}%{_userunitdir}
cat <<EOF > %{buildroot}%{_userunitdir}/espanso.service
[Unit]
Description=Espanso daemon
Documentation=https://espanso.org/docs/
After=default.target

[Service]
Type=simple
ExecStartPre=/usr/bin/bash -c 'mkdir -p %h/.config/espanso; cp -r --no-clobber %{_datadir}/espanso/skel/* %h/.config/espanso/'
ExecStart=%{_bindir}/espanso daemon
Restart=on-failure

[Install]
WantedBy=default.target
EOF

%post
# Apply the required Wayland capabilities
setcap "cap_dac_override+p" %{_bindir}/espanso || :

# Print a helpful post-install message only on fresh installations ($1 == 1)
if [ $1 -eq 1 ]; then
    echo -e "\n\e[1;32m=====================================================================\e[0m"
    echo -e "\e[1m Espanso installed successfully!\e[0m"
    echo -e " To enable and start the text expander for your user session, run:"
    echo -e ""
    echo -e "     \e[1;34msystemctl --user enable --now espanso\e[0m"
    echo -e "\e[1;32m=====================================================================\e[0m\n"
fi

%files
%{_bindir}/espanso
%{_userunitdir}/espanso.service
%{_datadir}/espanso/

%changelog
* Thu May 28 2026 Chris Huang <chris.huang@redhat.com> - 2.3.0-2
- Fixed missing config directory error on startup.
- Added automatic deployment of default expansion skeletons (base.yml).
- Added user post-install console notice to run systemctl.

* Tue May 26 2026 Chris Huang <chris.huang@redhat.com> - 2.3.0-1
- Initial Copr package release for Espanso v2.3.0 with Wayland features.