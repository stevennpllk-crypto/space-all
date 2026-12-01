module.exports = async (req, res) => {
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.setHeader('Access-Control-Allow-Methods', 'GET, OPTIONS');
  res.setHeader('Access-Control-Allow-Headers', 'Content-Type');
  res.setHeader('Cache-Control', 'public, s-maxage=300, stale-while-revalidate=600');
  if (req.method === 'OPTIONS') return res.status(204).end();
  if (req.method !== 'GET') return res.status(405).json({ error: 'Method not allowed' });
  const requestUrl = new URL(req.url || '/', 'https://' + (req.headers.host || 'jassim-cosmos.vercel.app'));
  const date = String((req.query && req.query.date) || requestUrl.searchParams.get('date') || '');
  if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) return res.status(400).json({ error: 'Use date=YYYY-MM-DD' });
  const parsedDate = new Date(date + 'T00:00:00Z');
  if (Number.isNaN(parsedDate.getTime()) || parsedDate.toISOString().slice(0, 10) !== date) return res.status(400).json({ error: 'Invalid date' });
  const next = new Date(parsedDate); next.setUTCDate(next.getUTCDate() + 1);
  const stop = next.toISOString().slice(0, 10);
  const targets = [
    { id: 'ceres', name: 'سيريس', command: '1;', type: 'dwarf-planet' },
    { id: 'pallas', name: 'بالاس', command: '2;', type: 'asteroid' },
    { id: 'vesta', name: 'فيستا', command: '4;', type: 'asteroid' },
    { id: 'eros', name: 'إيروس', command: '433;', type: 'asteroid' },
    { id: 'bennu', name: 'بينو', command: '101955;', type: 'asteroid' },
    { id: 'halley', name: 'مذنب هالي', command: '1P', type: 'comet' },
    { id: 'encke', name: 'مذنب إنكه', command: '2P', type: 'comet' },
    { id: 'tempel1', name: 'تمبل 1', command: '9P', type: 'comet' }
  ];
  const vectors = {}, unavailable = [];
  async function loadTarget(target) {
    for (let attempt = 0; attempt < 3; attempt++) {
      try {
        const params = new URLSearchParams({
          format: 'json', COMMAND: target.command, OBJ_DATA: 'NO', MAKE_EPHEM: 'YES',
          EPHEM_TYPE: 'VECTORS', CENTER: '500@10', START_TIME: date, STOP_TIME: stop,
          STEP_SIZE: '1 d', VEC_TABLE: '2', VEC_CORR: 'NONE', OUT_UNITS: 'AU-D',
          REF_PLANE: 'ECLIPTIC', REF_SYSTEM: 'J2000', CSV_FORMAT: 'YES'
        });
        const response = await fetch('https://ssd.jpl.nasa.gov/api/horizons.api?' + params.toString());
        if (!response.ok) throw new Error('JPL HTTP ' + response.status);
        const payload = await response.json();
        if (payload.error) throw new Error(payload.error);
        const block = String(payload.result || '').split('$$SOE')[1]?.split('$$EOE')[0] || '';
        const row = block.split(/\r?\n/).find(line => line.trim());
        const fields = row ? row.split(',').map(value => value.trim()) : [];
        const xyz = fields.slice(2, 5).map(Number);
        if (xyz.length !== 3 || !xyz.every(Number.isFinite)) throw new Error('Invalid vector row');
        vectors[target.id] = { name: target.name, type: target.type, x: xyz[0], y: xyz[1], z: xyz[2] };
        return;
      } catch (error) {
        if (attempt === 2) { unavailable.push({ id: target.id, reason: String(error.message || error) }); return; }
        await new Promise(resolve => setTimeout(resolve, 350 * (attempt + 1)));
      }
    }
  }
  let cursor = 0;
  async function worker() { while (cursor < targets.length) await loadTarget(targets[cursor++]); }
  await Promise.all([worker(), worker()]);
  if (!Object.keys(vectors).length) return res.status(502).json({ error: 'JPL returned no usable small-body vectors', unavailable });
  return res.status(200).json({
    source: 'NASA/JPL Horizons', center: 'Sun (500@10)', referencePlane: 'ECLIPTIC',
    referenceSystem: 'J2000', units: 'AU', epoch: date + 'T00:00:00',
    vectors, unavailable, complete: unavailable.length === 0
  });
};
