# D-FIFTY for Maschine+

D-FIFTY is a CreativeCave port of [Michi71’s PicoFaceD5](https://github.com/Michi71/PicoVintageSynthCollection/tree/main/instruments/PicoFaceD5) for standalone Maschine+ running NativeOS 2.4. The VST3 combines synthesized partials with optional PCM attacks and samples. It runs the PicoFaceD5 synthesis engine. It does not execute the original firmware.

[Install with Chrome](https://photogeen.github.io/creativecave-plugins/installer/?instrument=D-FIFTY) · [Download the SD ZIP](https://github.com/photogeen/maschine-vst-d-fifty/releases/latest) · [All instruments](https://photogeen.github.io/creativecave-plugins/)

![D-FIFTY overview](screens/overview.png)

## Play on Maschine+

![D-FIFTY player](screens/preview-1.png)

Select **CreativeCave → D-FIFTY** in VST3 Instruments. Open PANEL and touch the first two encoders for bank and preset lists. Turn to browse. Programs start at 00. The seven pages cover playback, controllers, the four partials and upper/lower tone settings. Selecting a different program resets the patch edits. Use Dual or Split to hear the lower tone in a Whole patch.

![Bank selection](screens/bank-list.png)
![Preset selection](screens/preset-list.png)

## Installation

Save your project and back up your card. For the graphical PANEL, export **Settings → System → Advanced → Custom Resources → EXPORT** once. In Chrome, select the card’s **Native Instruments** folder, choose D-FIFTY and enable PANEL. You can leave the personal files section empty. For a manual install, merge the release ZIP’s Native Instruments folder onto the card and follow **Setup.html** for PANEL. [Full instructions](https://github.com/photogeen/creativecave-plugins#installation)

Restart Maschine+, enable **Custom VSTs → RESCAN** and **Custom Resources → RELOAD**. Select D-FIFTY in the first Sound slot. Button 4 opens PANEL.

## Personal sound library

In the Chrome installer, add the two PCM dumps and any optional firmware or patch banks as individual files or ZIPs. Conversion takes place in your browser. The Roland factory bank adds 64 programs starting with Fantasia. With both PCM chips and that bank, you can browse 127 sounds across four banks.


The plug-in starts with 16 original sounds across Circuit Keys and Atmospheres. To add PCM support, open the following folder on your SD card.

`Native Instruments/VST/D-FIFTY.vst3/Contents/Resources/`

* **ROMs/** accepts personal IC30 and IC29 dumps (256 KiB each, CRC32 1461C0FB and E50599BF). Duplicate halves in a 512 KiB chip dump are handled automatically. Optional IC22 v1.06 supplies wave names. The PCM Attacks bank pairs 47 attacks with synthesized tones.
* **Banks/** accepts D-50 internal memory DT1 dumps in .syx or .mid files with the PCM pair present. Get the [factory patches from Roland](https://www.roland.com/us/support/by_product/all/general_apps_tools/24899a73-2733-4079-b91b-6f1015249f8b/) under their own terms and extract the MIDI file here. Restart after changing files. Bank names come from filenames and program names come from patch data. Keep the same files and order for existing projects because the selectors store normalized positions.

No firmware, wave dumps or factory programs are included in this repository.

## Development

Run `sh test-mac.sh --all --labels` on macOS with Rust, Python 3 and Clang. For the Maschine+ build install Zig, add Rust target x86_64-unknown-linux-gnu and run `sh build.sh`. Generate the PANEL assets with `python3 graphics.py` using Pillow and ImageMagick. Use the [shared PANEL template](https://github.com/photogeen/creativecave-plugins/tree/main/panel) for the controls.

Thanks to Michi71 and the PicoVintageSynthCollection contributors for the synthesis engine, mapping and ROM format research. See [upstream revision](upstream/REVISION) and [GPL-3.0-or-later license](LICENSE). The Maschine+ host bridge, original patches, controls, library importer and PANEL artwork are adaptations for this port. Third-party dependencies retain their respective licenses.
