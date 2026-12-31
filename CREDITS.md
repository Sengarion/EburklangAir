# Credits

## Recordings

Benjamin R. Thompson, Pakaphol Chitsakul and Michael C. Heilemann: *Dolby A Dataset*, 2026,
<https://huggingface.co/datasets/bthomp23/Dolby_A_Dataset>, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Used to fit and check
the model; the figures and fitted numbers here are derived from it. The recordings aren't included.

The dataset card asks to cite the paper *Dolby A: A Dataset and Case Study in Black-Box Modeling of a Nonlinear Audio Processor*, by the same
authors, in the Proceedings of the IEEE International Conference on Acoustics, Speech and Signal Processing, 2026.

## Hardware documents

Original manuals and schematics at the [Richard Hess archive](https://richardhess.com/manuals/Dolby/). Linked, not included.

## Libraries

[JUCE 9](https://juce.com), AGPLv3, for the plugin; it contains the VST3 SDK (MIT). [clap-juce-extensions](https://github.com/free-audio/clap-juce-extensions)
and [CLAP](https://github.com/free-audio/clap), MIT, for the CLAP version. Their source isn't included here. They and the libraries inside JUCE end up in the plugin; their licences are in
[THIRD_PARTY_NOTICES.txt](THIRD_PARTY_NOTICES.txt), which every download contains.

The panel's lettering is [Barlow](https://github.com/jpt/barlow) SemiBold by the Barlow Project Authors, SIL Open Font License 1.1
([licence](Source/plugin/font/OFL.txt)). The font is part of the plugin.

[Catch2](https://github.com/catchorg/Catch2), Boost Software License 1.0, for the tests.
