// Browser port of tht/process.py and tht/tessellation.py. tests/test_app.py checks it against the Python cipher.
const THT = (() => {
  const MASK = 0xf0;
  const SQ3 = Math.sqrt(3);
  const AXIS_SHIFTS = [
    [[1, 0], [2, 0], [-1, 0], [-2, 0]],
    [[0, 1], [0, 2], [0, -1], [0, -2]],
    [[-1, 1], [-2, 2], [1, -1], [2, -2]],
  ];
  const KITE_POINTS = (() => {
    const l0 = SQ3 / 6, l1 = 1 / 3, l2 = 0.5, l3 = SQ3 / 3, l4 = 2 / 3;
    return [[0, 0], [l4, 0], [l2, l0], [l1, l3], [0, l3], [-l1, l3], [-l2, l0], [-l4, 0], [-l2, -l0], [-l1, -l3], [0, -l3], [l1, -l3], [l2, -l0]];
  })();
  const KITE_CORNERS = [[0, 12, 1, 2], [0, 2, 3, 4], [0, 4, 5, 6], [0, 6, 7, 8], [0, 8, 9, 10], [0, 10, 11, 12]];
  const KITE_OFFSETS = KITE_CORNERS.map(corners => [0, 1].map(axis => corners.reduce((sum, i) => sum + KITE_POINTS[i][axis], 0) / 4));

  const kiteId = (x, y, z) => (x + 2048) * 32768 + (y + 2048) * 8 + z;
  const popcount = value => { let n = 0; while (value) { n += value & 1; value >>= 1; } return n; };
  const bitsOf = byte => byte.toString(2).padStart(8, "0");

  function kitePolygon(x, y, z) {
    const cx = x, cy = x * SQ3 / 3 + y * 2 * SQ3 / 3;
    return KITE_CORNERS[z].map(i => [cx + KITE_POINTS[i][0], cy + KITE_POINTS[i][1]]);
  }

  function kiteCenter([x, y, z]) {
    return [x + KITE_OFFSETS[z][0], x / SQ3 + y * 2 / SQ3 + KITE_OFFSETS[z][1]];
  }

  function hatCenter(hat) {
    const points = hat.map(kiteCenter);
    return [points.reduce((sum, p) => sum + p[0], 0) / 8, points.reduce((sum, p) => sum + p[1], 0) / 8];
  }

  function textToBytes(text) {
    return Array.from(text, char => char.codePointAt(0));
  }

  function xorKey(data, key, excludeLast = true) {
    return data.map((byte, i) => (excludeLast && i === data.length - 1 ? byte : byte ^ key[i % key.length]));
  }

  function combineKey(key) {
    let result = 0;
    for (const byte of key) {
      result ^= byte;
      result = ((result << 3) & 0xff) | (result >> 5);
    }
    return result;
  }

  function diffusion(data) {
    const ones = data.reduce((sum, byte) => sum + popcount(byte), 0);
    return ((ones * 73) ^ 137) % 256;
  }

  function trimZeros(bytes) {
    let end = bytes.length;
    while (end && bytes[end - 1] === 0) end--;
    return bytes.slice(0, end);
  }

  function shiftFor(basis) {
    const bits = [(basis >> 6) & 3, (basis >> 4) & 3, (basis >> 2) & 3];
    return bits.reduce(([x, y], value, axis) => [x + AXIS_SHIFTS[axis][value][0], y + AXIS_SHIFTS[axis][value][1]], [0, 0]);
  }

  function rotationFor(basis) {
    return (basis + (basis & 3)) % 5;
  }

  function rotateKite(x, y, z, index) {
    const rotated = [[-y, x + y], [-x - y, x], [-x, -y], [y, -x - y], [x + y, -x]][index];
    return [rotated[0], rotated[1], (z + index + 1) % 6];
  }

  function sha256(bytes) {
    const K = [];
    const H = [];
    for (let n = 2, found = 0; found < 64; n++) {
      let prime = true;
      for (let d = 2; d * d <= n; d++) if (n % d === 0) { prime = false; break; }
      if (!prime) continue;
      if (found < 8) H.push(Math.floor((Math.sqrt(n) % 1) * 2 ** 32));
      K.push(Math.floor((Math.cbrt(n) % 1) * 2 ** 32));
      found++;
    }
    const length = bytes.length;
    const padded = new Uint8Array(((length + 9 + 63) >> 6) << 6);
    padded.set(bytes);
    padded[length] = 0x80;
    new DataView(padded.buffer).setUint32(padded.length - 4, length * 8);
    new DataView(padded.buffer).setUint32(padded.length - 8, Math.floor(length / 2 ** 29));
    const view = new DataView(padded.buffer);
    const rotr = (x, n) => (x >>> n) | (x << (32 - n));
    const w = new Int32Array(64);
    const h = Int32Array.from(H.map(v => v | 0));
    for (let block = 0; block < padded.length; block += 64) {
      for (let i = 0; i < 16; i++) w[i] = view.getInt32(block + i * 4);
      for (let i = 16; i < 64; i++) {
        const s0 = rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3);
        const s1 = rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0;
      }
      let [a, b, c, d, e, f, g, hh] = h;
      for (let i = 0; i < 64; i++) {
        const s1 = rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25);
        const t1 = (hh + s1 + ((e & f) ^ (~e & g)) + (K[i] | 0) + w[i]) | 0;
        const s0 = rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22);
        const t2 = (s0 + ((a & b) ^ (a & c) ^ (b & c))) | 0;
        hh = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      [a, b, c, d, e, f, g, hh].forEach((value, i) => { h[i] = (h[i] + value) | 0; });
    }
    return Array.from(h, value => value >>> 0);
  }

  // Python's random.Random, seeded with a large integer given as 32-bit words, least significant first.
  class Mersenne {
    constructor(key) {
      const mt = this.mt = new Uint32Array(624);
      mt[0] = 19650218;
      for (let i = 1; i < 624; i++) mt[i] = Math.imul(mt[i - 1] ^ (mt[i - 1] >>> 30), 1812433253) + i;
      let i = 1, j = 0;
      for (let k = Math.max(624, key.length); k; k--) {
        mt[i] = (mt[i] ^ Math.imul(mt[i - 1] ^ (mt[i - 1] >>> 30), 1664525)) + key[j] + j;
        i++; j++;
        if (i >= 624) { mt[0] = mt[623]; i = 1; }
        if (j >= key.length) j = 0;
      }
      for (let k = 623; k; k--) {
        mt[i] = (mt[i] ^ Math.imul(mt[i - 1] ^ (mt[i - 1] >>> 30), 1566083941)) - i;
        i++;
        if (i >= 624) { mt[0] = mt[623]; i = 1; }
      }
      mt[0] = 0x80000000;
      this.index = 624;
    }

    next() {
      const mt = this.mt;
      if (this.index >= 624) {
        for (let k = 0; k < 624; k++) {
          const y = (mt[k] & 0x80000000) | (mt[(k + 1) % 624] & 0x7fffffff);
          mt[k] = mt[(k + 397) % 624] ^ (y >>> 1) ^ (y & 1 ? 0x9908b0df : 0);
        }
        this.index = 0;
      }
      let y = mt[this.index++];
      y ^= y >>> 11;
      y ^= (y << 7) & 0x9d2c5680;
      y ^= (y << 15) & 0xefc60000;
      y ^= y >>> 18;
      return y >>> 0;
    }

    below(n) {
      const bits = 32 - Math.clz32(n);
      let value = this.next() >>> (32 - bits);
      while (value >= n) value = this.next() >>> (32 - bits);
      return value;
    }
  }

  class Tessellation {
    constructor(hats, positions) {
      this.hats = hats;
      this.positions = positions;
      this.movedCache = new Map();
    }

    get ordered() {
      if (!this.sorted) {
        const rank = hat => hat.reduce((best, [x, y, z]) => Math.min(best, this.positions.get(kiteId(x, y, z)) ?? Infinity), Infinity);
        const ranked = this.hats.map(hat => [rank(hat), hat]);
        ranked.sort((a, b) => (a[0] < b[0] ? -1 : a[0] > b[0] ? 1 : 0));
        this.sorted = ranked.map(entry => entry[1]);
      }
      return this.sorted;
    }

    get kites() {
      if (!this.flat) this.flat = this.ordered.flat().map(([x, y, z]) => kiteId(x, y, z));
      return this.flat;
    }

    get kiteSet() {
      if (!this.set) this.set = new Set(this.kites);
      return this.set;
    }

    moved(basis) {
      if (!this.movedCache.has(basis)) {
        const [dx, dy] = shiftFor(basis);
        const index = rotationFor(basis);
        const hats = this.hats.map(hat => hat.map(([x, y, z]) => rotateKite(x + dx, y + dy, z, index)));
        this.movedCache.set(basis, new Tessellation(hats, this.positions));
      }
      return this.movedCache.get(basis);
    }

    write(data) {
      const ones = new Set();
      const kites = this.kites;
      for (let i = 0; i < data.length; i++) {
        for (let bit = 0; bit < 8; bit++) {
          const position = i * 8 + bit;
          if (position < kites.length && (data[i] >> (7 - bit)) & 1) ones.add(kites[position]);
        }
      }
      return ones;
    }

    read(ones) {
      return this.ordered.map(hat => hat.reduce((byte, [x, y, z]) => (byte << 1) | (ones.has(kiteId(x, y, z)) ? 1 : 0), 0));
    }

    coveredHats(other) {
      const covered = other.kiteSet;
      const index = this.ordered.findIndex(hat => hat.some(([x, y, z]) => !covered.has(kiteId(x, y, z))));
      return index < 0 ? this.ordered.length : index;
    }

    orderedHats(count) {
      return this.ordered.slice(0, count);
    }

    hatsNear(moved, limit) {
      return this.hats.filter((hat, i) => Math.hypot(...hatCenter(hat)) < limit || Math.hypot(...hatCenter(moved.hats[i])) < limit);
    }
  }

  // A whole generated tiling, held in typed arrays. It stores only as much of a message as it needs.
  class OpenTessellation {
    constructor(xs, ys, zs) {
      this.xs = xs;
      this.ys = ys;
      this.zs = zs;
      this.count = xs.length / 8;
      this.movedCache = new Map();
    }

    get distances() {
      if (!this.distance) {
        this.distance = new Float64Array(this.count);
        for (let hat = 0; hat < this.count; hat++) {
          let cx = 0, cy = 0;
          for (let kite = hat * 8; kite < hat * 8 + 8; kite++) {
            const offset = KITE_OFFSETS[this.zs[kite]];
            cx += this.xs[kite] + offset[0];
            cy += this.xs[kite] / SQ3 + this.ys[kite] * 2 / SQ3 + offset[1];
          }
          this.distance[hat] = Math.round(Math.hypot(cx / 8, cy / 8) * 1e6);
        }
      }
      return this.distance;
    }

    get order() {
      if (!this.sorted) {
        const distances = this.distances;
        this.sorted = Uint32Array.from({ length: this.count }, (_, i) => i).sort((a, b) => distances[a] - distances[b] || a - b);
      }
      return this.sorted;
    }

    hat(index) {
      return Array.from({ length: 8 }, (_, kite) => [this.xs[index * 8 + kite], this.ys[index * 8 + kite], this.zs[index * 8 + kite]]);
    }

    orderedHats(count) {
      return Array.from(this.order.subarray(0, count), index => this.hat(index));
    }

    moved(basis) {
      if (!this.movedCache.has(basis)) {
        const [dx, dy] = shiftFor(basis);
        const index = rotationFor(basis);
        const length = this.xs.length;
        const xs = new Int32Array(length), ys = new Int32Array(length), zs = new Int32Array(length);
        for (let i = 0; i < length; i++) {
          [xs[i], ys[i], zs[i]] = rotateKite(this.xs[i] + dx, this.ys[i] + dy, this.zs[i], index);
        }
        this.movedCache.set(basis, new OpenTessellation(xs, ys, zs));
      }
      return this.movedCache.get(basis);
    }

    write(data) {
      const ones = new Set();
      const order = this.order;
      for (let i = 0; i < Math.min(data.length, this.count); i++) {
        for (let bit = 0; bit < 8; bit++) {
          const kite = order[i] * 8 + bit;
          if ((data[i] >> (7 - bit)) & 1) ones.add(kiteId(this.xs[kite], this.ys[kite], this.zs[kite]));
        }
      }
      return ones;
    }

    read(ones) {
      const data = [];
      const order = this.order;
      let found = 0;
      for (let i = 0; i < this.count && found < ones.size; i++) {
        let byte = 0;
        for (let bit = 0; bit < 8; bit++) {
          const kite = order[i] * 8 + bit;
          const one = ones.has(kiteId(this.xs[kite], this.ys[kite], this.zs[kite])) ? 1 : 0;
          byte = (byte << 1) | one;
          found += one;
        }
        data.push(byte);
      }
      return data;
    }

    hatsNear(moved, limit) {
      const hats = [];
      const reach = Math.round(limit * 1e6);
      for (let i = 0; i < this.count; i++) if (this.distances[i] < reach || moved.distances[i] < reach) hats.push(this.hat(i));
      return hats;
    }
  }

  function create(data) {
    const positions = new Map();
    for (let i = 0; i < data.basis.length; i += 3) {
      const id = kiteId(data.basis[i], data.basis[i + 1], data.basis[i + 2]);
      if (!positions.has(id)) positions.set(id, i / 3);
    }
    const stored = data.tessellations.map(hats => new Tessellation(hats, positions));
    const generatedCache = new Map();
    let fullTiling = null;

    function wholeTiling() {
      if (!fullTiling) {
        const size = data.full.length / 3 * 8;
        const xs = new Int32Array(size), ys = new Int32Array(size), zs = new Int32Array(size);
        for (let i = 0, kite = 0; i < data.full.length; i += 3) {
          for (const [a, b, c] of data.shapes[data.full[i + 2]]) {
            xs[kite] = data.full[i] + a;
            ys[kite] = data.full[i + 1] + b;
            zs[kite++] = c;
          }
        }
        fullTiling = { xs, ys, zs };
      }
      return fullTiling;
    }

    function generatedTessellation(key) {
      if (generatedCache.has(key)) return generatedCache.get(key);
      const digest = sha256(new TextEncoder().encode(key)).reverse();
      while (digest.length > 1 && digest[digest.length - 1] === 0) digest.pop();
      const rng = new Mersenne(digest);
      const full = wholeTiling();
      const anchor = data.interior[rng.below(data.interior.length)];
      const turns = rng.below(6);
      const ax = full.xs[anchor * 8], ay = full.ys[anchor * 8];
      const length = full.xs.length;
      const xs = new Int32Array(length), ys = new Int32Array(length), zs = new Int32Array(length);
      for (let i = 0; i < length; i++) {
        let x = full.xs[i] - ax, y = full.ys[i] - ay;
        for (let turn = 0; turn < turns; turn++) [x, y] = [-y, x + y];
        xs[i] = x; ys[i] = y; zs[i] = (full.zs[i] + turns) % 6;
      }
      const tessellation = new OpenTessellation(xs, ys, zs);
      if (generatedCache.size >= 16) generatedCache.clear();
      generatedCache.set(key, tessellation);
      return tessellation;
    }

    function selectTessellation(key, keyBytes, source) {
      if (source === "generated") return { tessellation: generatedTessellation(key), index: null };
      const index = ((combineKey(keyBytes) * 31) ^ 55) % stored.length;
      return { tessellation: stored[index], index };
    }

    function validate(message, key, source) {
      if (!message || !key) throw new Error("Enter both a message and a key.");
      if (source === "generated" && message.length > data.maxMessage) throw new Error(`Messages can be up to ${data.maxMessage.toLocaleString()} characters.`);
      if (textToBytes(message + key).some(code => code > 255)) throw new Error("Use only characters up to code 255. Emoji and most non-Latin letters are not supported.");
      if (textToBytes(message).at(-1) === MASK) throw new Error("A message cannot end with the character ð. Add another character after it.");
    }

    function keyDetails(data, keyBytes) {
      const combined = combineKey(keyBytes);
      const scrambled = diffusion(data);
      return { combined, scrambled, basis: combined ^ scrambled, ones: data.reduce((sum, byte) => sum + popcount(byte), 0) };
    }

    function encrypt(message, key, source = "generated") {
      validate(message, key, source);
      const messageBytes = textToBytes(message);
      const keyBytes = textToBytes(key);
      const afterMask = messageBytes.map(byte => byte ^ MASK);
      const afterKey = xorKey(afterMask, keyBytes);
      const details = keyDetails(afterKey, keyBytes);
      const { tessellation, index } = selectTessellation(key, keyBytes, source);
      const moved = tessellation.moved(details.basis);
      const oneKites = tessellation.write(afterKey);
      const read = moved.read(oneKites);
      const count = read.reduce((sum, byte) => sum + popcount(byte), 0);
      const capacity = source === "generated" ? data.maxMessage : tessellation.coveredHats(moved);
      if (count !== details.ones) {
        throw new Error(`This message is too long for this key. Only the first ${capacity} characters are always safe with it. Try a shorter message or another key.`);
      }
      return { kind: "encrypt", source, message, key, messageBytes, keyBytes, afterMask, afterKey, ...details, tessellation, moved, tessellationIndex: index, oneKites, cipher: trimZeros(read), capacity, shift: shiftFor(details.basis), rotation: (rotationFor(details.basis) + 1) * 60 };
    }

    function decrypt(cipher, key, source = "generated") {
      if (!cipher.length || !key) throw new Error("Enter both a ciphertext and a key.");
      if (textToBytes(key).some(code => code > 255)) throw new Error("Use only key characters up to code 255.");
      const keyBytes = textToBytes(key);
      const details = keyDetails(cipher, keyBytes);
      const { tessellation, index } = selectTessellation(key, keyBytes, source);
      const moved = tessellation.moved(details.basis);
      const oneKites = moved.write(cipher);
      const afterKey = trimZeros(tessellation.read(oneKites));
      if (!afterKey.length) throw new Error("This key could not recover any data from the ciphertext.");
      const afterMask = xorKey(afterKey, keyBytes);
      // Padding was removed above. Trimming again would also drop a message's own trailing \x00 characters.
      const plain = afterMask.map(byte => byte ^ MASK);
      return { kind: "decrypt", source, key, keyBytes, cipher, afterKey, afterMask, plain, text: String.fromCharCode(...plain), ...details, tessellation, moved, tessellationIndex: index, oneKites, shift: shiftFor(details.basis), rotation: (rotationFor(details.basis) + 1) * 60 };
    }

    return { encrypt, decrypt };
  }

  return { create, bitsOf, popcount, kiteId, kitePolygon, hatCenter };
})();

if (typeof module !== "undefined") module.exports = THT;
