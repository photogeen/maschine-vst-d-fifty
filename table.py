# SPDX-License-Identifier: GPL-3.0-or-later
# Sample positions from Michi71's d5_sample_table.json. No PCM embedded.
from pathlib import Path
import json
samples=json.loads(Path('upstream/d5_sample_table.json').read_text())['samples']
assert len(samples)==100
with Path('upstream/d5_pcm_table.h').open('w') as f:
 print("""#pragma once
#include <cstdint>
namespace d5 {
struct PcmSample { uint32_t start,length; bool looped; float root_hz; char name[7]; };
inline constexpr uint32_t kPcmSampleRate=32000,kPcmWords=262144;
inline constexpr int kPcmCount=100;
inline constexpr PcmSample kPcmSamples[kPcmCount]={""",file=f)
 for s in samples:
  a=s['start'] or 0;b=s['end'] or 0
  assert 0<=a<=b<=262144
  print(' {%d,%d,%s,%.2ff,""},'%(a,b-a,str(s['looped']).lower(),s['root_hz'] or 0),file=f)
 print('};}',file=f)
