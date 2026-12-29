// Light, air and water for each kind of level. Colours are linear, not sRGB.
export const THEMES = {
  bay: { sun: [.6, .74, -.2], sunCol: [1.72, 1.55, 1.36], sky: [.42, .50, .70], ground: [.21, .185, .215], fog: [.115, .245, .43], fogD: .0068, back: 0, deck: 0, deep: [.034, .125, .265], shallow: [.085, .25, .43], bridge: [1, 1, 1] },
  canyon: { sun: [.62, .7, -.2], sunCol: [1.75, 1.5, 1.2], sky: [.44, .48, .6], ground: [.3, .22, .16], fog: [.44, .235, .11], fogD: .0068, back: 1, deck: 1, deep: [.26, .105, .04], shallow: [.62, .30, .12], bridge: [.74, .72, .70] },
  sunset: { sun: [.76, .52, -.3], sunCol: [2.2, 1.28, .74], sky: [.40, .36, .58], ground: [.25, .16, .19], fog: [.62, .26, .15], fogD: .0068, back: 0, deck: 0, deep: [.05, .075, .20], shallow: [.62, .25, .16], bridge: [1, 1, 1] },
  frost: { sun: [.5, .8, -.2], sunCol: [1.5, 1.55, 1.68], sky: [.5, .6, .8], ground: [.29, .32, .38], fog: [.42, .56, .72], fogD: .0085, back: 0, deck: 0, deep: [.05, .16, .24], shallow: [.18, .38, .47], bridge: [1, 1, 1] },
};
