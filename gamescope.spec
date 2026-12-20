%bcond_with wlroots

Name:           gamescope
Version:        3.17.3
Release:        2
Summary:        SteamOS session compositing window manager
Group:          System/Libraries
License:        BSD
URL:            https://github.com/Plagman/gamescope
Source0:        https://github.com/Plagman/gamescope/archive/%{version}/%{name}-%{version}.tar.gz
Source1:        https://github.com/Joshua-Ashton/vkroots/archive/vkroots-20733b938267dcac60f6ac105dbb757f9cc8df9c.tar.gz
Source2:        https://github.com/Joshua-Ashton/reshade/archive/reshade-696b14cd6006ae9ca174e6164450619ace043283.tar.gz
# As long as there are no problems, let's use wlroots from the system repository
%if %{with wlroots}
Source3:        https://github.com/Joshua-Ashton/wlroots/archive/wlroots-c08d99437ec8bb56a703f04ad1ef199502c62d10.tar.gz
%endif
Patch0:         0001-cstdint.patch
# No need to force submodules in case of libliftoff because version packaged by OMV is exactly same as puted into submodule
Patch1:          no-submodule-for-libliftoff.patch
Patch2:          Use-system-stb-glm.patch
#Patch3:		 gamescope-openmandriva-wlroots-0.20.patch

BuildRequires:  meson
BuildRequires:  ninja
BuildRequires:  git
BuildRequires:  hwdata
BuildRequires:  pkgconfig(benchmark)
BuildRequires:  pkgconfig(catch2-with-main)
BuildRequires:  pkgconfig(glm)
BuildRequires:  pkgconfig(x11)
BuildRequires:  pkgconfig(xdamage)
BuildRequires:  pkgconfig(xcomposite)
BuildRequires:  pkgconfig(xmu)
BuildRequires:  pkgconfig(xcursor)
BuildRequires:  pkgconfig(xrender)
BuildRequires:  pkgconfig(xext)
BuildRequires:  pkgconfig(xfixes)
BuildRequires:  pkgconfig(xxf86vm)
BuildRequires:  pkgconfig(xtst)
BuildRequires:  pkgconfig(xres)
BuildRequires:  pkgconfig(libavif)
BuildRequires:  pkgconfig(xcb-ewmh)
BuildRequires:  pkgconfig(xcb-errors)
BuildRequires:  pkgconfig(lcms2)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(libdecor-0)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libeis-1.0)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(libseat)
BuildRequires:  pkgconfig(luajit)
BuildRequires:  pkgconfig(vulkan)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(wayland-protocols)
BuildRequires:  pkgconfig(xwayland)
BuildRequires:  pkgconfig(SPIRV-Headers)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(sdl2)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(libinput)
BuildRequires:  pkgconfig(wlroots-0.20)
BuildRequires:  pkgconfig(libliftoff)
BuildRequires:  pkgconfig(libcap)
BuildRequires:  pkgconfig(libdisplay-info)
#BuildRequires:  pkgconfig(openvr)
BuildRequires:  glslang
BuildRequires:  glslang-devel
BuildRequires:  stb-devel

Requires: %{_lib}liftoff0
Requires: x11-server-xwayland

%description
Gamescope is the micro-compositor formerly known as steamcompmgr.
In an embedded session usecase, gamescope does the same thing as steamcompmgr, but with less extra copies and latency:
It's getting game frames through Wayland by way of Xwayland, so there's no copy within X itself before it gets the frame.
It can use DRM/KMS to directly flip game frames to the screen, even when stretching or when notifications are up, removing another copy.
When it does need to composite with the GPU, it does so with async Vulkan compute, 
meaning you get to see your frame quick even if the game already has the GPU busy with the next frame.

%prep
%autosetup -p1 -a2 -N

pushd subprojects
rm -rf vkroots
tar xf %{SOURCE1}
mv vkroots-20733b938267dcac60f6ac105dbb757f9cc8df9c vkroots
popd
# Push in reshade from sources instead of submodule            
pushd src
rm -rf reshade
tar xf %{SOURCE2}
mv reshade-696b14cd6006ae9ca174e6164450619ace043283 reshade
popd

%if %{with wlroots}
pushd subprojects
rm -rf wlroots
tar xf %{SOURCE3}
mv wlroots-c08d99437ec8bb56a703f04ad1ef199502c62d10 wlroots
popd
%endif

%autopatch -p1

# Replace spirv-headers include with the system directory            
sed -i 's^../thirdparty/SPIRV-Headers/include/spirv/^/usr/include/spirv/^' src/meson.build

%build
#sed -i '\/stb/d' meson.build
#sed -i '\/force_fallback/d' meson.build # NO!
#sed -i '/force_fallback_for/s/libliftoff,//' meson.build

#FIXME temporarily allow old libdisplay-info
#sed -i "/'libdisplay-info'/,/)/ s/>= 0\.4\.0/>= 0.3.0/" src/meson.build


# Needed as of Clang 23 RC:  error: module declaration must not come from an #include directive 342 | module _module;
export CXXFLAGS="%{optflags} -fno-cxx-modules"
%meson   \
          -Dpipewire=enabled \
          -Denable_openvr_support=false
%meson_build

%install
%meson_install

rm -rf %{buildroot}/%{_includedir}/vkroots.h
rm -rf %{buildroot}/%{_libdir}/pkgconfig/vkroots.pc
rm -rf %{buildroot}/usr/lib64/libwlroots.a
rm -rf %{buildroot}/usr/lib64/pkgconfig/wlroots.pc
rm -rf %{buildroot}/usr/include/wlr/
rm -rf %{buildroot}/%{_includedir}/wlroots-0.18/
rm -rf %{buildroot}/%{_libdir}/libwlroots-0.18.a
rm -rf %{buildroot}/%{_libdir}/pkgconfig/wlroots-0.18.pc


%files
%license LICENSE
%doc README.md
%caps(CAP_SYS_NICE=pe) %{_bindir}/gamescope
%{_bindir}/gamescopestream
%{_bindir}/gamescopectl
%{_bindir}/gamescopereaper
%{_bindir}/gamescope-type
%{_libdir}/libVkLayer_FROG_gamescope_wsi_*.so
%{_datadir}/vulkan/implicit_layer.d/VkLayer_FROG_gamescope_wsi.*.json
%{_datadir}/gamescope/scripts/
%{_datadir}/gamescope/looks/
#exclude %{datadir}/include/vkroots.h
#exclude %{libdir}/lib64/pkgconfig/vkroots.pc
