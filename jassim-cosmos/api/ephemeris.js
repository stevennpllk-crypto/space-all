module.exports = async (req, res) => {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  res.setHeader('Cache-Control', 's-maxage=300, stale-while-revalidate=600');
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'GET') return res.status(405).json({ error: 'Method not allowed' });

  const requestUrl = new URL(req.url || '/', 'https://' + (req.headers.host || 'jassim-cosmos.vercel.app'));
  const date = String((req.query && req.query.date) || requestUrl.searchParams.get('date') || '');
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) {
    return res.status(400).json({ error: 'Use date=YYYY-MM-DD', received: date });
  }
  const next = new Date(date + 'T00:00:00Z');
  if (Number.isNaN(next.getTime())) return res.status(400).json({ error: 'Invalid date' });
  next.setUTCDate(next.getUTCDate() + 1);
  const stop = next.toISOString().slice(0, 10);
  const targets = { mercury: '199', venus: '299', earth: '399', mars: '499', jupiter: '599', saturn: '699', uranus: '799', neptune: '899' };

  try {
    const entries = await Promise.all(Object.entries(targets).map(async ([name, id]) => {
      const params = new URLSearchParams({
        format: 'json', COMMAND: id, OBJ_DATA: 'NO', MAKE_EPHEM: 'YES',
        EPHEM_TYPE: 'VECTORS', CENTER: '500@10',
        START_TIME: date, STOP_TIME: stop, STEP_SIZE: '1 d',
        VEC_TABLE: '2', VEC_CORR: 'NONE', OUT_UNITS: 'AU-D',
        REF_PLANE: 'ECLIPTIC', REF_SYSTEM: 'J2000', CSV_FORMAT: 'YES'
      });
      const response = await fetch('https://ssd.jpl.nasa.gov/api/horizons.api?' + params.toString());
      if (!response.ok) throw new Error('JPL HTTP ' + response.status + ' for ' + name);
      const payload = await response.json();
      if (payload.error) throw new Error(payload.error);
      const block = String(payload.result || '').split('$$SOE')[1]?.split('$$EOE')[0] || '';
      const vectorLine = block.split(/\r?\n/).find(line => /\bX\s*=/.test(line));
      const number = '[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[Ee][+-]?\d+)?';
      const match = vectorLine && vectorLine.match(new RegExp('X\\s*=\\s*(' + number + ')\\s+Y\\s*=\\s*(' + number + ')\\s+Z\\s*=\\s*(' + number + ')', 'i'));
      if (!match) throw new Error('Could not parse JPL vector for ' + name + ': ' + block.slice(0, 180));
      return [name, { x: Number(match[1]), y: Number(match[2]), z: Number(match[3]) }];
    }));
    return res.status(200).json({
      source: 'NASA/JPL Horizons', center: 'Sun (500@10)',
      referencePlane: 'ECLIPTIC', referenceSystem: 'J2000',
      units: 'AU', epoch: date + 'T00:00:00', vectors: Object.fromEntries(entries)
    });
  } catch (error) {
    return res.status(502).json({ error: 'JPL ephemeris request failed', detail: String(error.message || error) });
  }
};
