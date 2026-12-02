"""Publish only due, user-approved website videos. Run in repository root."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse,json,hashlib,html,shutil

def due_entries(items,now,existing):
 return [x for x in items if datetime.fromisoformat(x['publish_at'])<=now and f"approved-video:{x['marker']}" not in existing]

def main():
 p=argparse.ArgumentParser();p.add_argument('--dry-run',action='store_true');p.add_argument('--at',help='Only allowed with --dry-run');a=p.parse_args()
 if a.at and not a.dry_run:p.error('--at requires --dry-run')
 base=Path(__file__).resolve().parent;repo=base.parents[2]
 assert (repo/'docs/shipin.html').is_file(),repo
 items=json.loads((base/'manifest.json').read_text(encoding='utf-8'))
 now=datetime.fromisoformat(a.at) if a.at else datetime.now(ZoneInfo('Asia/Shanghai'))
 if now.tzinfo is None:p.error('Timezone required')
 page=repo/'docs/shipin.html';text=page.read_text(encoding='utf-8');due=due_entries(items,now,text)
 for x in due:
  src=repo/'视频/成片'/x['folder'];video=src/x['video'];cover=src/'独立封面.jpg'
  for path,key in [(video,'video_sha256'),(cover,'cover_sha256')]:
   assert hashlib.sha256(path.read_bytes()).hexdigest()==x[key],f'Media changed: {path}'
  print(('DRY RUN: ' if a.dry_run else 'PUBLISH: ')+x['marker'])
  if a.dry_run:continue
  for source,suffix in [(video,'.mp4'),(cover,'.jpg')]:shutil.copy2(source,repo/'docs/video'/(x['slug']+suffix))
  parts='\n'.join('      <p>'+html.escape(block).replace('\n','<br>')+'</p>' for block in x['body'].split('\n\n'))
  note='周边分段实拍' if x['folder']=='镜头先吃饱' else '往期实拍'
  card=f'''    <!-- approved-video:{x['marker']} -->
    <section id="{x['marker']}">
      <h2>{html.escape(x['title'])}</h2>
      <figure class="vid tall" style="max-width:360px;margin:0 auto">
        <video src="video/{x['slug']}.mp4" poster="video/{x['slug']}.jpg" controls playsinline preload="none" data-user="paused" aria-label="{html.escape(x['title'])}"></video>
        <figcaption>{note}</figcaption>
      </figure>
{parts}
    </section>
'''
  anchor='    <!-- approved-video:';pos=text.find(anchor)
  assert pos>=0,'Channel anchor missing'
  text=text[:pos]+card+text[pos:]
 if due and not a.dry_run:page.write_text(text,encoding='utf-8')
 print(json.dumps({'now':now.isoformat(),'due':len(due),'dry_run':a.dry_run},ensure_ascii=False))
if __name__=='__main__':main()
