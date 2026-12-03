// 已知舊版部署目錄（27612c5、d2e2618）之 { catalogHash, lessonHash } 配對（已排除 updatedAt），
// 供 syncCatalog 在舊版資料遷移時驗證現存課程與 state.catalog[id] 確實對應同一版未修改目錄，才允許自動升級。
export const LEGACY_CATALOG_LESSON_HASHES: Record<string, readonly { catalogHash: string; lessonHash: string }[]> = {
  "g8-1-1a": [
    {
      "catalogHash": "6eab9fe4",
      "lessonHash": "90493865"
    },
    {
      "catalogHash": "b76e6814",
      "lessonHash": "8a7dc3cd"
    }
  ],
  "g8-1-1b": [
    {
      "catalogHash": "c5fad084",
      "lessonHash": "66785192"
    },
    {
      "catalogHash": "9d8fb466",
      "lessonHash": "277752"
    }
  ],
  "g8-1-1c": [
    {
      "catalogHash": "f94eb7f7",
      "lessonHash": "9d34e113"
    },
    {
      "catalogHash": "169d8aa7",
      "lessonHash": "703c4779"
    }
  ],
  "g8-1-1d": [
    {
      "catalogHash": "4793dc20",
      "lessonHash": "bf08db5"
    },
    {
      "catalogHash": "b9ba3f7b",
      "lessonHash": "bda82548"
    }
  ],
  "g8-1-2a": [
    {
      "catalogHash": "7c288ebc",
      "lessonHash": "547b591d"
    },
    {
      "catalogHash": "455d373",
      "lessonHash": "3b03757e"
    }
  ],
  "g8-1-2b": [
    {
      "catalogHash": "be82696d",
      "lessonHash": "834b079a"
    },
    {
      "catalogHash": "6cbf5535",
      "lessonHash": "8b109b4a"
    }
  ],
  "g8-1-2c": [
    {
      "catalogHash": "a354532a",
      "lessonHash": "7f24ec12"
    },
    {
      "catalogHash": "52a5910e",
      "lessonHash": "10c7c29e"
    }
  ],
  "g8-1-2d": [
    {
      "catalogHash": "7dd945fd",
      "lessonHash": "1f390c07"
    },
    {
      "catalogHash": "3afc7dbc",
      "lessonHash": "3b7ab688"
    }
  ],
  "g8-1-3a": [
    {
      "catalogHash": "5d10e580",
      "lessonHash": "5225b0d2"
    },
    {
      "catalogHash": "627fd473",
      "lessonHash": "dfa58ce1"
    }
  ],
  "g8-1-3b": [
    {
      "catalogHash": "5a6717b9",
      "lessonHash": "789e78c6"
    },
    {
      "catalogHash": "bcebcfd9",
      "lessonHash": "b5fa4e86"
    }
  ],
  "g8-1-3c": [
    {
      "catalogHash": "ec8ace44",
      "lessonHash": "abe4b381"
    },
    {
      "catalogHash": "8d5ac169",
      "lessonHash": "8bd92a58"
    }
  ],
  "g8-1-3d": [
    {
      "catalogHash": "c409dda9",
      "lessonHash": "3e0d2ad2"
    },
    {
      "catalogHash": "287787db",
      "lessonHash": "46fd8c90"
    }
  ],
  "g8-1-3e": [
    {
      "catalogHash": "ac192a67",
      "lessonHash": "a476e98c"
    },
    {
      "catalogHash": "a5ba5b7e",
      "lessonHash": "807fec43"
    }
  ],
  "g8-1-3f": [
    {
      "catalogHash": "cd482bcd",
      "lessonHash": "fe889dc9"
    },
    {
      "catalogHash": "455cda93",
      "lessonHash": "d9cecdd7"
    }
  ],
  "g8-2-1a": [
    {
      "catalogHash": "ca45a497",
      "lessonHash": "a4b4974f"
    },
    {
      "catalogHash": "22b9bd34",
      "lessonHash": "c842d37a"
    }
  ],
  "g8-2-1b": [
    {
      "catalogHash": "53a414f8",
      "lessonHash": "5763f9bb"
    },
    {
      "catalogHash": "2ae770",
      "lessonHash": "167191c3"
    }
  ],
  "g8-2-1c": [
    {
      "catalogHash": "de96a2c0",
      "lessonHash": "cb490140"
    },
    {
      "catalogHash": "a5c8ff4d",
      "lessonHash": "a516d7ad"
    }
  ],
  "g8-2-1d": [
    {
      "catalogHash": "de1a79ff",
      "lessonHash": "e79ef95a"
    },
    {
      "catalogHash": "42bcfe14",
      "lessonHash": "bf536ae9"
    }
  ],
  "g8-2-1e": [
    {
      "catalogHash": "598f261c",
      "lessonHash": "b82fd9ca"
    },
    {
      "catalogHash": "5bea75b5",
      "lessonHash": "35d03403"
    }
  ],
  "g8-2-1f": [
    {
      "catalogHash": "1fe8f52b",
      "lessonHash": "b515c55a"
    },
    {
      "catalogHash": "7fc7c0bc",
      "lessonHash": "90c011bd"
    }
  ],
  "g8-2-2a": [
    {
      "catalogHash": "db309873",
      "lessonHash": "c378d76d"
    },
    {
      "catalogHash": "7ac778c",
      "lessonHash": "d1c0f46e"
    }
  ],
  "g8-2-2b": [
    {
      "catalogHash": "c4e84928",
      "lessonHash": "6ef8afec"
    },
    {
      "catalogHash": "e3afd035",
      "lessonHash": "943ab5ed"
    }
  ],
  "g8-2-2c": [
    {
      "catalogHash": "673a7842",
      "lessonHash": "8c96c4e7"
    },
    {
      "catalogHash": "b1c7d7d1",
      "lessonHash": "7437c6ee"
    }
  ],
  "g8-2-2d": [
    {
      "catalogHash": "990e9aeb",
      "lessonHash": "c9d82d6c"
    },
    {
      "catalogHash": "a2c8557d",
      "lessonHash": "ff8eee18"
    }
  ],
  "g8-2-3a": [
    {
      "catalogHash": "d918509c",
      "lessonHash": "a5d1ae5b"
    },
    {
      "catalogHash": "27e2d55c",
      "lessonHash": "83bcef99"
    }
  ],
  "g8-2-3b": [
    {
      "catalogHash": "54f08ba6",
      "lessonHash": "eb63dfd9"
    },
    {
      "catalogHash": "836e60ec",
      "lessonHash": "9c8caee5"
    }
  ],
  "g8-2-3c": [
    {
      "catalogHash": "b18a40f7",
      "lessonHash": "55684709"
    },
    {
      "catalogHash": "c9d12c7b",
      "lessonHash": "c5f89413"
    }
  ],
  "g8-3-1a": [
    {
      "catalogHash": "7f2dc079",
      "lessonHash": "1f26eb81"
    },
    {
      "catalogHash": "16da3464",
      "lessonHash": "a2c0f8e0"
    }
  ],
  "g8-3-1b": [
    {
      "catalogHash": "bb75f37d",
      "lessonHash": "90ae4382"
    },
    {
      "catalogHash": "7dafa7d7",
      "lessonHash": "155f0534"
    }
  ],
  "g8-3-1c": [
    {
      "catalogHash": "e77b73c4",
      "lessonHash": "4e00fb77"
    },
    {
      "catalogHash": "cdb48d4d",
      "lessonHash": "6ed55844"
    }
  ],
  "g8-3-1d": [
    {
      "catalogHash": "d082a1ae",
      "lessonHash": "e914ae58"
    },
    {
      "catalogHash": "2c91097b",
      "lessonHash": "b027ae8b"
    }
  ],
  "g8-3-2a": [
    {
      "catalogHash": "2e9897f7",
      "lessonHash": "a875b6dd"
    },
    {
      "catalogHash": "8e57db54",
      "lessonHash": "5f85fd5e"
    }
  ],
  "g8-3-2b": [
    {
      "catalogHash": "3c735c18",
      "lessonHash": "49b7bb80"
    },
    {
      "catalogHash": "7926308d",
      "lessonHash": "1e731123"
    }
  ],
  "g8-3-2c": [
    {
      "catalogHash": "63d6bbe7",
      "lessonHash": "2e5d43e1"
    },
    {
      "catalogHash": "f39e7c78",
      "lessonHash": "3fb632e6"
    }
  ],
  "g8-3-2d": [
    {
      "catalogHash": "96342220",
      "lessonHash": "495937c9"
    },
    {
      "catalogHash": "40278b81",
      "lessonHash": "2f2d4bca"
    }
  ],
  "g8-4-1a": [
    {
      "catalogHash": "6ac6479",
      "lessonHash": "42950317"
    },
    {
      "catalogHash": "f8937838",
      "lessonHash": "2fd738ca"
    }
  ],
  "g8-4-1b": [
    {
      "catalogHash": "57e48250",
      "lessonHash": "345730a"
    },
    {
      "catalogHash": "3a921ae4",
      "lessonHash": "7bde379c"
    }
  ],
  "g8-4-1c": [
    {
      "catalogHash": "1ca446a4",
      "lessonHash": "8f358145"
    },
    {
      "catalogHash": "7e04938c",
      "lessonHash": "5d75ef9f"
    }
  ],
  "g8-4-1d": [
    {
      "catalogHash": "d9e17d66",
      "lessonHash": "8cff568b"
    },
    {
      "catalogHash": "152ae4",
      "lessonHash": "a25b0469"
    }
  ],
  "g8-4-2a": [
    {
      "catalogHash": "4ed7c0f3",
      "lessonHash": "e9dbfba0"
    },
    {
      "catalogHash": "67b31d50",
      "lessonHash": "4ae9f597"
    }
  ],
  "g8-4-2b": [
    {
      "catalogHash": "a72fe380",
      "lessonHash": "a1277802"
    },
    {
      "catalogHash": "237f594e",
      "lessonHash": "b60bd18a"
    }
  ],
  "g8-4-2c": [
    {
      "catalogHash": "85b0845d",
      "lessonHash": "c4838040"
    },
    {
      "catalogHash": "ccd550ff",
      "lessonHash": "b19c2caa"
    }
  ],
  "g8-4-2d": [
    {
      "catalogHash": "2c5977ad",
      "lessonHash": "e0d47e1"
    },
    {
      "catalogHash": "2d4aaf64",
      "lessonHash": "46be9576"
    }
  ],
  "g8-4-2e": [
    {
      "catalogHash": "417b3d8d",
      "lessonHash": "a4183d0e"
    },
    {
      "catalogHash": "d3237e42",
      "lessonHash": "555f0543"
    }
  ],
  "g8-4-2f": [
    {
      "catalogHash": "3550a47e",
      "lessonHash": "91dcc605"
    },
    {
      "catalogHash": "5496b76",
      "lessonHash": "9e5e41e5"
    }
  ],
  "g8-4-3a": [
    {
      "catalogHash": "8b0430b0",
      "lessonHash": "4be172b6"
    },
    {
      "catalogHash": "27683a00",
      "lessonHash": "b5d20d92"
    }
  ],
  "g8-4-3b": [
    {
      "catalogHash": "17f61fb",
      "lessonHash": "bbde4281"
    },
    {
      "catalogHash": "1d9bd8b6",
      "lessonHash": "9ae160c0"
    }
  ],
  "g8-4-3c": [
    {
      "catalogHash": "b171a53",
      "lessonHash": "3528ab0e"
    },
    {
      "catalogHash": "d2aa52a0",
      "lessonHash": "3ef87c1f"
    }
  ],
  "g8-5a": [
    {
      "catalogHash": "e643d41c",
      "lessonHash": "644eb0be"
    },
    {
      "catalogHash": "d0c6b474",
      "lessonHash": "2ca24304"
    }
  ],
  "g8-5b": [
    {
      "catalogHash": "2b7a94d2",
      "lessonHash": "54177f1e"
    },
    {
      "catalogHash": "2a1a771b",
      "lessonHash": "e1828ddb"
    }
  ],
  "g8-5c": [
    {
      "catalogHash": "33d2189b",
      "lessonHash": "3db0769e"
    },
    {
      "catalogHash": "c813da8f",
      "lessonHash": "8e0f47ae"
    }
  ],
  "g8-5d": [
    {
      "catalogHash": "1a1d1537",
      "lessonHash": "fe46d1ab"
    },
    {
      "catalogHash": "6a2a9a85",
      "lessonHash": "d0369f15"
    }
  ],
  "g8-sum-square": [
    {
      "catalogHash": "a5812a7d",
      "lessonHash": "ef703413"
    },
    {
      "catalogHash": "9a6622a1",
      "lessonHash": "cb9500e2"
    }
  ],
  "g9-1-1a": [
    {
      "catalogHash": "3bff3b0a",
      "lessonHash": "2aff7bdd"
    },
    {
      "catalogHash": "59055e95",
      "lessonHash": "d9d16ec6"
    }
  ],
  "g9-1-1b": [
    {
      "catalogHash": "3e3ac778",
      "lessonHash": "4c4595c"
    },
    {
      "catalogHash": "5369652a",
      "lessonHash": "fb9d21c0"
    }
  ],
  "g9-1-1c": [
    {
      "catalogHash": "7951ba3e",
      "lessonHash": "d3e8513"
    },
    {
      "catalogHash": "69d20aa6",
      "lessonHash": "e1d843d7"
    }
  ],
  "g9-1-2a": [
    {
      "catalogHash": "78734e2c",
      "lessonHash": "47d52ba4"
    },
    {
      "catalogHash": "caedb4cc",
      "lessonHash": "f9fc0b4e"
    }
  ],
  "g9-1-2b": [
    {
      "catalogHash": "54cd2514",
      "lessonHash": "f7b313eb"
    },
    {
      "catalogHash": "eaee711b",
      "lessonHash": "4c6c9ef4"
    }
  ],
  "g9-1-2c": [
    {
      "catalogHash": "fea850d6",
      "lessonHash": "82f0ae24"
    },
    {
      "catalogHash": "45c2375f",
      "lessonHash": "85369a3b"
    }
  ],
  "g9-1-2d": [
    {
      "catalogHash": "2e637700",
      "lessonHash": "2f9c8801"
    },
    {
      "catalogHash": "e690bd69",
      "lessonHash": "9350b2f0"
    }
  ],
  "g9-1-3a": [
    {
      "catalogHash": "2bcff66b",
      "lessonHash": "3b9d4b74"
    },
    {
      "catalogHash": "50478d43",
      "lessonHash": "660bb88"
    }
  ],
  "g9-1-3b": [
    {
      "catalogHash": "f44c2132",
      "lessonHash": "9371a183"
    },
    {
      "catalogHash": "42a67ab2",
      "lessonHash": "2df63bd9"
    }
  ],
  "g9-1-3c": [
    {
      "catalogHash": "4059cd07",
      "lessonHash": "ad882d16"
    },
    {
      "catalogHash": "6a4826b3",
      "lessonHash": "1583809a"
    }
  ],
  "g9-1-3d": [
    {
      "catalogHash": "69aaee91",
      "lessonHash": "99ba33f3"
    },
    {
      "catalogHash": "68a28955",
      "lessonHash": "26c7a283"
    }
  ],
  "g9-1-4a": [
    {
      "catalogHash": "602ae399",
      "lessonHash": "261120c4"
    },
    {
      "catalogHash": "1811e79a",
      "lessonHash": "3b58d5f"
    }
  ],
  "g9-1-4b": [
    {
      "catalogHash": "ba50db56",
      "lessonHash": "de22ca0a"
    },
    {
      "catalogHash": "1f7196b",
      "lessonHash": "94f09575"
    }
  ],
  "g9-1-4c": [
    {
      "catalogHash": "8a024bfa",
      "lessonHash": "8ca3a171"
    },
    {
      "catalogHash": "e8a60354",
      "lessonHash": "637d6b1"
    }
  ],
  "g9-2-1a": [
    {
      "catalogHash": "b26ed822",
      "lessonHash": "ed11b56b"
    },
    {
      "catalogHash": "51b43d1f",
      "lessonHash": "5be940fc"
    }
  ],
  "g9-2-1b": [
    {
      "catalogHash": "dfac813a",
      "lessonHash": "85775b16"
    },
    {
      "catalogHash": "d402b56f",
      "lessonHash": "dd779315"
    }
  ],
  "g9-2-1c": [
    {
      "catalogHash": "30a100e1",
      "lessonHash": "9eb436a0"
    },
    {
      "catalogHash": "d4a627ad",
      "lessonHash": "874fd10a"
    }
  ],
  "g9-2-2a": [
    {
      "catalogHash": "29c6e4b",
      "lessonHash": "d6c0b996"
    },
    {
      "catalogHash": "790e2a07",
      "lessonHash": "a0cc647e"
    }
  ],
  "g9-2-2b": [
    {
      "catalogHash": "642cef55",
      "lessonHash": "4e78c77"
    },
    {
      "catalogHash": "908ccac9",
      "lessonHash": "524a4639"
    }
  ],
  "g9-2-2c": [
    {
      "catalogHash": "d790e370",
      "lessonHash": "2281d6a2"
    },
    {
      "catalogHash": "9588d9ce",
      "lessonHash": "bc1d536c"
    }
  ],
  "g9-2-2d": [
    {
      "catalogHash": "8faa6d13",
      "lessonHash": "16e8808e"
    },
    {
      "catalogHash": "e4251a4e",
      "lessonHash": "7759ddeb"
    }
  ],
  "g9-3-1a": [
    {
      "catalogHash": "a58d7e4e",
      "lessonHash": "367c01e8"
    },
    {
      "catalogHash": "4cde2937",
      "lessonHash": "4fc2172f"
    }
  ],
  "g9-3-1b": [
    {
      "catalogHash": "697c5b45",
      "lessonHash": "515607fd"
    },
    {
      "catalogHash": "4eeedfd",
      "lessonHash": "4673b531"
    }
  ],
  "g9-3-1c": [
    {
      "catalogHash": "a95da21",
      "lessonHash": "3d6fb837"
    },
    {
      "catalogHash": "be2e1a20",
      "lessonHash": "2e182e1a"
    }
  ],
  "g9-3-1d": [
    {
      "catalogHash": "1f2ddcc7",
      "lessonHash": "a3229479"
    },
    {
      "catalogHash": "d797a0b1",
      "lessonHash": "ef2cd45b"
    }
  ],
  "g9-3-1e": [
    {
      "catalogHash": "27a9e0fd",
      "lessonHash": "8bc6074"
    },
    {
      "catalogHash": "3bca0480",
      "lessonHash": "a9a9b5bf"
    }
  ],
  "g9-3-2a": [
    {
      "catalogHash": "f51b0cab",
      "lessonHash": "fdd69e8b"
    },
    {
      "catalogHash": "c43eff8d",
      "lessonHash": "4a205efb"
    }
  ],
  "g9-3-2b": [
    {
      "catalogHash": "d0afce3e",
      "lessonHash": "30dc232e"
    },
    {
      "catalogHash": "7d2cd8b8",
      "lessonHash": "8b1c0e1a"
    }
  ],
  "g9-3-2c": [
    {
      "catalogHash": "212b3549",
      "lessonHash": "efe5925"
    },
    {
      "catalogHash": "7f67a6ff",
      "lessonHash": "4e55c6c1"
    }
  ],
  "g9-3-2d": [
    {
      "catalogHash": "4af82c8b",
      "lessonHash": "a3524c5f"
    },
    {
      "catalogHash": "f697cd16",
      "lessonHash": "e8b3db9e"
    }
  ],
  "g9-3-2e": [
    {
      "catalogHash": "23751914",
      "lessonHash": "34e59e97"
    },
    {
      "catalogHash": "61288eac",
      "lessonHash": "a8be57b1"
    }
  ],
  "g9-3-2f": [
    {
      "catalogHash": "d3a75999",
      "lessonHash": "744582c"
    },
    {
      "catalogHash": "62686a08",
      "lessonHash": "cbde8c83"
    }
  ],
  "gender-joke": [
    {
      "catalogHash": "f05b60a2",
      "lessonHash": "ea0fc4f2"
    }
  ]
};
