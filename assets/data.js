// Site sections and the text for each video.
// Videos themselves come from media.js (made automatically from portfolio-content/).

const SITE = {
  // fallback image until a video is added to "00 Showreel"
  showreelFallback: "https://mir-s3-cdn-cf.behance.net/projects/max_808_webp/caebe6241223635.Y3JvcCwzMzY3LDI2MzMsMCww.png",
  categories: [
    { slug: "reels-edit", cover: "assets/covers/reels-edit.jpg", name: "Reels Edit", short: "Vertical reels with pace, captions and sound", tall: true },
    { slug: "motion-graphics", cover: "assets/covers/motion-graphics.jpg", name: "Motion Graphics", short: "Explainers, infographics and animated outros" },
    { slug: "video-editing-ai", cover: "assets/covers/video-editing-ai.jpg", name: "Video Editing & AI", short: "AI-driven films, corporate and event edits" },
    { slug: "social-media-animation", cover: "assets/covers/social-media-animation.jpg", name: "Social Media Animation", short: "Motion posts and campaigns for Gulf brands" },
  ],
};

// Text for each video, by its file name. t = title, s = short description, top = show first,
// thumb = force the thumbnail shape (e.g. "16/9" shows a vertical video as a wide tile).
// DRAFT titles: we'll write the real descriptions together, one by one.
const TEXT = {
  "1-Corporate Program Booth Portrait-1.mp4": { t: "DZRT Campaign" },
  "1080x1440_TAB.mp4": { t: "Mobily, Points for School" },
  "AL WAFAI 7.mp4": { t: "Al Wafai Lighting, Interiors" },
  "AL WAFAI_6.mp4": { t: "Al Wafai Lighting, Riyadh" },
  "Mobily - Flag Day_1080x1920.mp4": { t: "Mobily, Saudi Flag Day", top: true },
  "وطن V2 - ZED_1080x1350.mp4": { t: "Tameeni, Watan" },

  "AQNUN8Iz16By-MUqKgptc8DMY-DZDhJasCrmDxR4kD1UN9P6FlOAnqAK-K3rRIe3yTuPwGNety5Ue41wE5_YHmCYAQX40QurrLjHWKo_1_chf3_prob4.mp4": { t: "Agent Intro Reel", top: 2 },
  "Converto_Remedia_1_Talking head_1.mp4": { t: "Converto Remedia, Talking Head" },
  "From first fixer-upper to forever home, I’m here for every step. 🏡✨I don’t believe in “one and _1_chf3_prob4.mp4": { t: "Fixer-Upper to Forever Home" },
  "Jad_2.mp4": { t: "Jad, Agent Reel" },
  "SaveVid.Net_AQM72WmaYxiUlzkllFXjJLvVPXPbWzQa_Ih1JbWDGVZXEvheQLJ37KZbNcwuyqrkj92rKTYBlgtfk5l3AOzIHn0Rh58w_OnkDlpxtOs.mp4": { t: "City Living Reel" },
  "SaveVid.Net_AQMOVlhI7yNDzaYtDDiKlWPydy0NDr4UbZOIFgaDIeiIvQR11rkcNvXw02cnRVkJlSCSvhBBp9nf4nxdzP33-OAlrA7QWW8m_gSZEws.mp4": { t: "The Combo" },
  "SaveVid.Net_AQMpYI9Pb6WQ2PWAnkcbfiJwomAVP_X29UFIjT7qErocTNnMWycifI70MNF-ZksGY-pv9JRhDfZaM-hL_Q481ym8AANcLXjlz4BIifQ_1_chf3_prob4.mp4": { t: "Neighborhood Tour" },
  "SaveVid.Net_AQMsX8Nc4LH2wdYAV_I_bRcobDsM9FDDjRHIkXDuyZIACjflcqoEU9QC1xsIn68GPN_3zWsmR91rxOiX0I2j30cS_HDSX0DTOewbnGw.mp4": { t: "This Is Corbett" },
  "SaveVid.Net_AQNFKGl-XpnjogJ9u8ZHhqwlvqzSMNNmzqW01jg4udyOR6mg-F-VsMIAkhD-J4uy7LJAPr5Ky4P6-oBYFBIBikd9wZNRMZK8W8fR-68.mp4": { t: "Results-Driven Agent" },
  "SaveVid.Net_AQNa3OecMiDJhN_N17B9jliFsXrdglVRumdsF3peHRC_uexdL9pwtfix3l_hCRap4Lu-wPgmHNbB_Yo7Z25G39TdNRQcEOh3gWH7ixQ.mp4": { t: "Downtown Agent Reel" },
  "SaveVid.Net_AQNq_FW4DBlPVeAWR8QRqpFNUcPmzVV9o_5s5DT2FasC02aGvyVLnvOPQdNsWtmwKX0dB5Poc4nNXxfI5LBainDV8mk2C4npl0wYte4.mp4": { t: "Brokerage Office Tour" },
  "SaveVid.Net_AQOILySshy1jbgiFWI4PvDPOBgr3LtrVW9U8jKpoO__yex9lBDnBhkkMBVdcCEq0akLawf2OPlPsRiVir9Qi9N4T.mp4": { t: "New Build Walkthrough" },
  "SaveVid.Net_AQONbrVFHMF4TkLbMLKDi5mAZeQDOF_vnCqV0Lzip0kPlTxQ1M51bDO-ITmAQtWOnWRUNvGusXQf3uV68TN_8qocDyRbfldVnt7kJu8.mp4": { t: "If You Want Your Home" },
  "SaveVid.Net_AQOkQSMBqW4Hlwhp-0N8mUAxvh2GLeqGZ0aLCz5zTmEupHm1Pg0XmHGgAYFI-efxEpQ8iynj5Ulqw5qAOBfC4Z6K.mp4": { t: "Winter Listing" },
  "SaveVid.Net_AQOnyZj-s0heankDwlixZu5mqucLpD5duqUbl-ZKySIf-oq8cl4kBP3jlnGrukYg9GF31FmnKbnZorFNJyhBk5FpAWVQiqO1aGwHLPA.mp4": { t: "New Construction Kitchen", top: 4 },
  "SaveVid.Net_AQPHBplN-MqM0Qp0TCKLYPjqc4m9gobINLRJH0LvQXhiX1EmFkG_zFL0ei4Pj3cnKFW5JRmxdlwml7KPCDXCaq6x_sKj7p9_-Id2vd8.mp4": { t: "Agent Lifestyle Reel" },
  "SaveVid.Net_AQPlCA3CLvcqBY95rW9_xknl_6SEk4y0uESI8ZDGzC-pZBgIBdAPTw6w9JOdPf16JG_P-PVQD0hZ1WPtI1HM292r_NRPILRY2VmOuk4.mp4": { t: "Ready to Move In" },
  "Theres levels to this. I’ve partnered with Claudio to bring elite-tier production to Wisconsin._1_chf3_prob4.mp4": { t: "Elite Production, Wisconsin", top: 1 },
  "YOSEF WEIL 13_Giddy's Catering_1.mp4": { t: "Giddy's Catering" },
  "YOSEF WEIL 14.mp4": { t: "Home Interior Tour" },
  "YOSEF WEIL 15.mp4": { t: "Bay Bridge Run" },
  "YOSEF WEIL 7.mp4": { t: "Event Recap", top: 3 },
  "installation_04_media_2_SUKAZA RUBY_1_prob4.mp4": { t: "Sukaza Ruby, Home Tour" },
  "📍630 S Main St, Markesan, WI$280,000☑️3 Bed☑️2.5 Bath☑️2-car attached garage☑️1,822 SqFtWant to_1_chf3_prob4.mp4": { t: "630 S Main St, Markesan" },

  "1920x1080_Without Music.mp4": { t: "ZOI Ice Tea, Knights", top: true },
  "2.mp4": { t: "Mobily App, We Serve You" },
  "W_378_Harry Potter OSN+  November + December.mp4": { t: "Mobily x OSN+, Harry Potter", top: true },
  "Wholesale _ Submarine Networks World 2026 Theme - Design_1.mp4": { t: "Mobily, Submarine Networks 2026" },
  "SCREEN+Music.mp4": { t: "Event Screen Content" },
  "W_308-5.mp4": { t: "Corporate Event Film" },

  "1920X1080_تاميني فوتجي - اغسطس.mp4": { t: "Tameeni, August Campaign" },
  "Draft_2.mp4": { t: "Business App Explainer" },
  "JAD_4_BAYVIEW v7 — MASTER (60 fps).mp4": { t: "Bayview, Property Motion Graphics", top: true, thumb: "16/9" },
  "OUTRO.mp4": { t: "Animated Outro" },
  "W_258_Mobily -Wholesale Portfolio Video 2025-Design_1920x1080.mp4": { t: "Mobily Wholesale Portfolio 2025", top: true },

  // added 2026-12-16
  "Creative Cloud Player 1.0.110.mp4": { t: "Sobhy Kaber, 3D & VFX" },
  "Promotion video for Al-Wafai Lighting system [1080p60].mp4": { t: "Al Wafai Lighting, New Cairo Showroom" },
  "Creative Cloud Player 1.0.110.ts": { t: "Chery, Service Center App" },
  "Creative Cloud Player 1.0.1210.ts": { t: "Kinetic UI Animation" },

  // showreel (00 Showreel)
  "SHOWREEL 2026 - MAIN_1_chf3.mp4": { t: "Showreel 2026" },
};
