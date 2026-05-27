Name:           espanso
Version:        2.3.0
Release:        1%{?dist}
Summary:        A privacy-first, cross-platform text expander (Wayland build)

License:        GPLv3
URL:            https://espanso.org
Source0:        https://github.com/espanso/espanso/archive/refs/tags/v%{version}.tar.gz

# Map the DNF build requirements you listed into the spec format
BuildRequires:  make
BuildRequires:  gcc-c++
BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  wl-clipboard
BuildRequires:  libxkbcommon-devel
BuildRequires:  dbus-devel
BuildRequires:  wxGTK-devel

# Runtime requirements for the end user's machine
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
# Direct cargo to keep its downloaded crates inside the build directory
export CARGO_HOME="$PWD/.cargo"
cargo build -p espanso --release --no-default-features --features modulo,vendored-tls,wayland

%install
install -d %{buildroot}%{_bindir}
install -m 0755 target/release/espanso %{buildroot}%{_bindir}/espanso

%files
%{_bindir}/espanso

%changelog
* Tue May 26 2026 Your Name chris.huang@redhat.com - 2.3.0-1
- Initial Copr package release for Espanso v2.3.0 with Wayland features.