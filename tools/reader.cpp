// Exercise the real firmware loader with the X3 host-test flash and mapping budgets.
#include <filesystem>
#include <fstream>
#include <iostream>
#include <vector>
#include "SimNorFlash.h"
#include "TtfFamily.h"
#include "TtfFont.h"
#include "TtfRasterizer.h"

namespace fs = std::filesystem;

struct File {
    std::ifstream stream;
    bool seekSet(uint32_t offset) { return bool(stream.seekg(offset)); }
    int read(void* dest, uint32_t size) {
        stream.read(static_cast<char*>(dest), size);
        return stream.gcount();
    }
};

// Render every GID including unencoded substitutions. Emit selected bitmaps
// as unpacked coverage digits for the visual comparison.
int scan(const fs::path& path) {
    std::vector<uint8_t> data(fs::file_size(path));
    std::ifstream file(path, std::ios::binary);
    if (!file.read(reinterpret_cast<char*>(data.data()), data.size())) return 9;
    FontBytes bytes(data.data(), data.size());
    ttf::Face face;
    ttf::Rasterizer raster;
    constexpr unsigned ppem = 32 * 64;
    if (ttf::parseFace(bytes, &face) != ttf::FaceStatus::Ok ||
        !raster.allocate(ttf::planScratch(face, ppem, ttf::kPoolBytesSd))) return 10;
    EpdGlyph g{};
    for (unsigned gid = 0; gid < face.numGlyphs; ++gid) {
        auto status = raster.render(bytes, face, gid, ppem, &g);
        if (status != ttf::Status::Ok)
            std::cout << "missing " << gid << " " << ttf::statusName(status) << '\n';
    }
    for (char32_t cp : std::u32string(U"臺灣鬱豔龘漢體閱讀書。AgHfiéQ")) {
        auto gid = ttf::glyphIndex(bytes, face, cp);
        if (!gid || raster.render(bytes, face, gid, ppem, &g) != ttf::Status::Ok) continue;
        std::cout << uint32_t(cp) << " " << g.left << " " << g.top << " " << int(g.width) << " ";
        for (int i=0; i<g.width*g.height; ++i)
            std::cout << ((raster.output()[i/4] >> (6-2*(i%4))) & 3);
        std::cout << '\n';
    }
    return 0;
}

int main(int argc, char** argv) {
    if (argc == 3 && std::string(argv[1]) == "--scan") return scan(argv[2]);
    if (argc < 2 || argc > 5) return 1;
    constexpr uint32_t budget = 3538944 - 65536;
    File files[4];
    ttf::FileSource sources[4]{};
    ttf::FileProbe probes[4]{};
    uint32_t flashBytes[4]{}, sdBytes[4]{};
    const int count = argc - 1;
    for (int i = 0; i < count; ++i) {
        fs::path path(argv[i+1]);
        files[i].stream.open(path, std::ios::binary);
        sources[i] = ttf::fileSource(files[i], fs::file_size(path));
        auto& p = probes[i];
        p = ttf::probeFile(sources[i]);
        if (p.style < 0 || p.variable) return 2;
        p.style |= ttf::fileNameStyle(path.filename().c_str());
        flashBytes[i] = p.flashBytes;
        sdBytes[i] = p.sdBytes;
        std::cout << path.filename() << " style=" << p.style << " weight=" << p.weight << '\n';
    }
    int selected[4];
    if (!ttf::assignStyles(probes, count, selected)) return 3;
    if (!ttf::fitsStore(flashBytes, sdBytes, count, budget, 32)) return 4;
    TtfFontSet::Files family[1]{};
    int used = 0;
    for (int s = 0; s < 4; ++s) {
        if (selected[s] < 0) continue;
        family[0][s] = sources[selected[s]];
        ++used;
    }
    if (used != count) return 5;
    SimNorFlash flash(budget);
    TtfFontSet set(flash);
    const uint8_t identity[glyphstore::kIdentityBytes] = {1};
    if (!set.load(family, 1, identity)) return 6;
    auto& font = *set.font(0);
    for (int pt : {10, 12, 16, 18}) {
        if (!font.setBodySize(pt)) return 7;
        for (int s = 0; s < 4; ++s) {
            if (!font.glyph(s, 'A')) return 8;
            if (selected[s] < 0) continue;
            std::cout << pt << "pt style=" << s << " missing:";
            for (char32_t cp : std::u32string(U"臺灣鬱豔龘漢體閱讀書。")) {
                if (!font.glyph(s, cp)) std::cout << " " << std::hex << uint32_t(cp) << std::dec;
            }
            std::cout << '\n';
        }
    }
    return 0;
}
