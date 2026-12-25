shader_type canvas_item;
render_mode unshaded, blend_disabled;
// BC7 encoder, mode 6 for plain blocks and mode 5 (alpha apart) for outlines: each 4x4 block of the source becomes 16 bytes, written as four RGBA8 pixels side by side.
uniform sampler2D source : filter_nearest, repeat_disable;

vec4 texel(ivec2 p) {
	return floor(texelFetch(source, p, 0) * 255.0 + 0.5);
}

void put(inout uvec4 w, inout int at, uint value, int bits) {
	int k = at >> 5;
	int s = at & 31;
	w[k] |= value << uint(s);
	if (s + bits > 32) {
		w[k + 1] |= value >> uint(32 - s);
	}
	at += bits;
}

// How far the drawn block is from the source, colours counting as much as they show.
float gap(vec4 want, vec4 got) {
	vec3 e = (want.rgb - got.rgb) * want.a / 255.0;
	float a = want.a - got.a;
	return dot(e, e) + 2.0 * a * a;
}

// Colours along one line and alpha along its own, four steps each.
float mode5(vec4 c[16], out uvec4 w) {
	vec3 mean = vec3(0.0);
	float sum = 0.0;
	float a0 = 255.0;
	float a1 = 0.0;
	for (int i = 0; i < 16; i++) {
		mean += c[i].rgb * c[i].a;
		sum += c[i].a;
		a0 = min(a0, c[i].a);
		a1 = max(a1, c[i].a);
	}
	mean /= max(sum, 1.0);
	mat3 m = mat3(vec3(0.0), vec3(0.0), vec3(0.0));
	for (int i = 0; i < 16; i++) {
		vec3 d = c[i].rgb - mean;
		vec3 e = d * c[i].a / 255.0;
		m += mat3(e * d.x, e * d.y, e * d.z);
	}
	vec3 axis = vec3(0.299, 0.587, 0.114);
	for (int n = 0; n < 6; n++) {
		vec3 v = m * axis;
		float l = max(abs(v.x), max(abs(v.y), abs(v.z)));
		if (l > 0.0) {
			axis = v / l;
		}
	}
	axis = normalize(axis);
	float t0 = 1e9;
	float t1 = -1e9;
	for (int i = 0; i < 16; i++) {
		if (c[i].a > 8.0) {
			float t = dot(c[i].rgb - mean, axis);
			t0 = min(t0, t);
			t1 = max(t1, t);
		}
	}
	if (t0 > t1) {
		t0 = 0.0;
		t1 = 0.0;
	}
	uvec3 qa = uvec3(clamp(floor((mean + axis * t0) * 127.0 / 255.0 + 0.5), 0.0, 127.0));
	uvec3 qb = uvec3(clamp(floor((mean + axis * t1) * 127.0 / 255.0 + 0.5), 0.0, 127.0));
	vec3 da = vec3((qa << uvec3(1u)) | (qa >> uvec3(6u)));
	vec3 db = vec3((qb << uvec3(1u)) | (qb >> uvec3(6u)));
	int weights[4] = {0, 21, 43, 64};
	uint ci[16];
	uint ai[16];
	float total = 0.0;
	for (int i = 0; i < 16; i++) {
		float e0 = 1e12;
		float f0 = 1e12;
		vec4 got = vec4(0.0);
		for (int k = 0; k < 4; k++) {
			vec3 rgb = floor(mix(da, db, float(weights[k]) / 64.0) + 0.5);
			float al = floor(mix(a0, a1, float(weights[k]) / 64.0) + 0.5);
			vec3 e = rgb - c[i].rgb;
			if (dot(e, e) < e0) {
				e0 = dot(e, e);
				ci[i] = uint(k);
				got.rgb = rgb;
			}
			if (abs(al - c[i].a) < f0) {
				f0 = abs(al - c[i].a);
				ai[i] = uint(k);
				got.a = al;
			}
		}
		total += gap(c[i], got);
	}
	uint ea = uint(a0);
	uint eb = uint(a1);
	if (ci[0] > 1u) {
		uvec3 sq = qa;
		qa = qb;
		qb = sq;
		for (int i = 0; i < 16; i++) {
			ci[i] = 3u - ci[i];
		}
	}
	if (ai[0] > 1u) {
		uint sq = ea;
		ea = eb;
		eb = sq;
		for (int i = 0; i < 16; i++) {
			ai[i] = 3u - ai[i];
		}
	}
	w = uvec4(0u);
	int at = 0;
	put(w, at, 32u, 8);
	for (int k = 0; k < 3; k++) {
		put(w, at, qa[k], 7);
		put(w, at, qb[k], 7);
	}
	put(w, at, ea, 8);
	put(w, at, eb, 8);
	for (int i = 0; i < 16; i++) {
		put(w, at, ci[i], i == 0 ? 1 : 2);
	}
	for (int i = 0; i < 16; i++) {
		put(w, at, ai[i], i == 0 ? 1 : 2);
	}
	return total;
}

void fragment() {
	ivec2 out_px = ivec2(FRAGCOORD.xy);
	ivec2 base = ivec2(out_px.x >> 2, out_px.y) * 4;
	vec4 c[16];
	vec4 mean = vec4(0.0);
	float opaque = 0.0;
	for (int i = 0; i < 16; i++) {
		c[i] = texel(base + ivec2(i & 3, i >> 2));
	}
	// colour under transparent pixels does not matter: take the average of the visible ones
	vec3 seen = vec3(0.0);
	for (int i = 0; i < 16; i++) {
		seen += c[i].rgb * c[i].a;
		opaque += c[i].a;
	}
	seen = opaque > 0.0 ? seen / opaque : vec3(0.0);
	vec4 plain[16];
	for (int i = 0; i < 16; i++) {
		plain[i] = c[i];
		if (c[i].a < 1.0) {
			c[i].rgb = seen;
		}
		mean += c[i] / 16.0;
	}
	// main axis by power iteration on the covariance
	mat4 m = mat4(vec4(0.0), vec4(0.0), vec4(0.0), vec4(0.0));
	vec4 lo = vec4(255.0);
	vec4 hi = vec4(0.0);
	for (int i = 0; i < 16; i++) {
		vec4 d = c[i] - mean;
		m += mat4(d * d.x, d * d.y, d * d.z, d * d.w);
		lo = min(lo, c[i]);
		hi = max(hi, c[i]);
	}
	vec4 axis = hi - lo + vec4(0.001, 0.002, 0.0015, 0.0005);
	// signs of the start vector follow the covariance with the widest channel
	int wide = 0;
	for (int k = 1; k < 4; k++) {
		if (m[k][k] > m[wide][wide]) {
			wide = k;
		}
	}
	for (int k = 0; k < 4; k++) {
		if (m[wide][k] < 0.0) {
			axis[k] = -axis[k];
		}
	}
	for (int n = 0; n < 6; n++) {
		vec4 v = m * axis;
		float l = max(max(abs(v.x), abs(v.y)), max(abs(v.z), abs(v.w)));
		if (l > 0.0) {
			axis = v / l;
		}
	}
	axis = normalize(axis);
	float t0 = 1e9;
	float t1 = -1e9;
	for (int i = 0; i < 16; i++) {
		float t = dot(c[i] - mean, axis);
		t0 = min(t0, t);
		t1 = max(t1, t);
	}
	vec4 a = clamp(mean + axis * t0, 0.0, 255.0);
	vec4 b = clamp(mean + axis * t1, 0.0, 255.0);
	// one least-squares pass on the endpoints
	float saa = 0.0;
	float sab = 0.0;
	float sbb = 0.0;
	vec4 sa = vec4(0.0);
	vec4 sb = vec4(0.0);
	vec4 way = b - a;
	float len = dot(way, way);
	if (len > 1.0) {
		for (int i = 0; i < 16; i++) {
			float q = floor(clamp(dot(c[i] - a, way) / len, 0.0, 1.0) * 15.0 + 0.5) / 15.0;
			saa += (1.0 - q) * (1.0 - q);
			sab += q * (1.0 - q);
			sbb += q * q;
			sa += c[i] * (1.0 - q);
			sb += c[i] * q;
		}
		float det = saa * sbb - sab * sab;
		if (abs(det) > 0.01) {
			vec4 na = (sa * sbb - sb * sab) / det;
			vec4 nb = (sb * saa - sa * sab) / det;
			a = clamp(na, 0.0, 255.0);
			b = clamp(nb, 0.0, 255.0);
		}
	}
	// 7 bits per channel and one shared low bit per endpoint; the alpha channel chooses it
	uvec4 qa;
	uvec4 qb;
	uint pa = 0u;
	uint pb = 0u;
	float best_a = 1e9;
	float best_b = 1e9;
	for (uint p = 0u; p < 2u; p++) {
		uvec4 ua = uvec4(clamp(floor((a - float(p)) * 0.5 + 0.5), 0.0, 127.0));
		uvec4 ub = uvec4(clamp(floor((b - float(p)) * 0.5 + 0.5), 0.0, 127.0));
		vec4 ea = vec4(ua * 2u + p) - a;
		vec4 eb = vec4(ub * 2u + p) - b;
		// fully clear and fully opaque must stay so
		float fa = dot(ea, ea) + ((a.a < 0.5 || a.a > 254.5) ? ea.a * ea.a * 100.0 : 0.0);
		float fb = dot(eb, eb) + ((b.a < 0.5 || b.a > 254.5) ? eb.a * eb.a * 100.0 : 0.0);
		if (fa < best_a) {
			best_a = fa;
			qa = ua;
			pa = p;
		}
		if (fb < best_b) {
			best_b = fb;
			qb = ub;
			pb = p;
		}
	}
	vec4 da = vec4(qa * 2u + pa);
	vec4 db = vec4(qb * 2u + pb);
	uint idx[16];
	way = db - da;
	len = max(dot(way, way), 1.0);
	int weights[16] = {0, 4, 9, 13, 17, 21, 26, 30, 34, 38, 43, 47, 51, 55, 60, 64};
	float total = 0.0;
	for (int i = 0; i < 16; i++) {
		int g = int(clamp(dot(c[i] - da, way) / len, 0.0, 1.0) * 15.0 + 0.5);
		float e0 = 1e12;
		int pick = g;
		for (int k = max(g - 1, 0); k <= min(g + 1, 15); k++) {
			vec4 e = da + way * float(weights[k]) / 64.0 - c[i];
			float s = dot(e, e);
			if (s < e0) {
				e0 = s;
				pick = k;
			}
		}
		idx[i] = uint(pick);
		total += gap(plain[i], da + way * float(weights[pick]) / 64.0);
	}
	// the first index has an implied zero high bit
	if (idx[0] > 7u) {
		uvec4 sq = qa;
		qa = qb;
		qb = sq;
		uint sp = pa;
		pa = pb;
		pb = sp;
		for (int i = 0; i < 16; i++) {
			idx[i] = 15u - idx[i];
		}
	}
	uvec4 w = uvec4(0u);
	int at = 0;
	put(w, at, 64u, 7);
	for (int k = 0; k < 4; k++) {
		put(w, at, qa[k], 7);
		put(w, at, qb[k], 7);
	}
	put(w, at, pa, 1);
	put(w, at, pb, 1);
	put(w, at, idx[0], 3);
	for (int i = 1; i < 16; i++) {
		put(w, at, idx[i], 4);
	}
	uvec4 w5;
	if (total > 40.0 && mode5(plain, w5) < total) {
		w = w5;
	}
	uint word = w[out_px.x & 3];
	COLOR = vec4(uvec4(word, word >> 8u, word >> 16u, word >> 24u) & uvec4(255u)) / 255.0;
}
