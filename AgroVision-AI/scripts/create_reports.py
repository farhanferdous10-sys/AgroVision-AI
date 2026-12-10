"""Build academic PDFs from verified project evidence, then render all pages."""
import json
from pathlib import Path
from xml.etree import ElementTree as ET
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Image, PageBreak
import pymupdf

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs'
RENDER=ROOT/'tmp/pdfs'
RENDER.mkdir(parents=True,exist_ok=True)
ink=colors.HexColor('#183e2b'); muted=colors.HexColor('#627561'); lime=colors.HexColor('#e8efdc')
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='CoverTitle',fontName='Helvetica-Bold',fontSize=29,leading=33,textColor=ink,spaceAfter=16))
styles.add(ParagraphStyle(name='Deck',fontName='Helvetica',fontSize=13,leading=19,textColor=muted,spaceAfter=15))
styles.add(ParagraphStyle(name='Section',fontName='Helvetica-Bold',fontSize=13,leading=17,textColor=ink,spaceBefore=13,spaceAfter=7))
styles.add(ParagraphStyle(name='Text',fontName='Helvetica',fontSize=10,leading=15,textColor=colors.HexColor('#344b38'),spaceAfter=9))
styles.add(ParagraphStyle(name='Note',fontName='Helvetica',fontSize=8,leading=11,textColor=muted,spaceAfter=9))
styles.add(ParagraphStyle(name='Kicker',fontName='Helvetica-Bold',fontSize=9,leading=13,textColor=muted,spaceAfter=14))


def p(text,style='Text'):
    return Paragraph(text,styles[style])


def table(rows,widths):
    t=Table([[p(str(c),'Note') for c in row] for row in rows],colWidths=widths,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),lime),('VALIGN',(0,0),(-1,-1),'TOP'),
                          ('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),
                          ('TOPPADDING',(0,0),(-1,-1),8),('BOTTOMPADDING',(0,0),(-1,-1),3),
                          ('LINEBELOW',(0,0),(-1,-1),.4,colors.HexColor('#dce5d3'))]))
    return t


def picture(path,width,max_height):
    im=Image(str(path)); ratio=min(width/im.imageWidth,max_height/im.imageHeight)
    im.drawWidth=im.imageWidth*ratio; im.drawHeight=im.imageHeight*ratio
    return im


def frame(canvas,doc):
    w,h=A4
    canvas.setStrokeColor(colors.HexColor('#dce5d3'));canvas.line(48,h-38,w-48,h-38)
    canvas.setFont('Helvetica',8);canvas.setFillColor(muted)
    canvas.drawString(48,h-28,'AGROVISION AI  /  CAPSTONE PROJECT')
    canvas.drawString(48,29,'Evidence-based development | 11 December 2026')
    canvas.drawRightString(w-48,29,str(doc.page))


def build(name,story):
    doc=SimpleDocTemplate(str(OUT/name),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=58,bottomMargin=49,
                         title=name.replace('_',' ').replace('.pdf',''),author='AgroVision AI project')
    doc.build(story,onFirstPage=frame,onLaterPages=frame)
    pdf=pymupdf.open(OUT/name)
    for i,page in enumerate(pdf):
        page.get_pixmap(matrix=pymupdf.Matrix(1.4,1.4)).save(RENDER/f'{Path(name).stem}-{i+1}.png')
    print(name,len(pdf),'pages')
    return len(pdf)


title='An Intelligent Lychee Leaf Disease Detection and Advisory System Using YOLO26n and Generative AI'
proposal=[p('PROJECT PROPOSAL','Kicker'),p('AgroVision AI','CoverTitle'),p(title,'Deck'),
 p('1. Problem and motivation','Section'),
 p('Lychee growers need accessible support when leaf symptoms appear, yet expert observation may not be immediately available. Similar visible symptoms can have different causes, while poor image quality and unfamiliar growing conditions make automated identification uncertain. This project proposes a practical screening workflow that combines a trained object detector with cautious, bilingual agricultural guidance.'),
 p('2. Research and engineering objectives','Section'),
 p('Integrate the supplied YOLO26n checkpoint without retraining; verify all class IDs and original validation metrics; display spatial detections and confidence transparently; provide English and Bengali advice grounded in actual model output; retain private observation history; and deliver reproducible source, tests and deployment instructions.'),
 p('3. Scope and proposed solution','Section'),
 p('The system focuses exclusively on seven lychee leaf classes: curl, deficiency, felt, fungal leaf spot, healthy, blight and gall. A user uploads a photograph, chooses a confidence threshold and receives bounding boxes mapped to the oriented image. A separate advisor uses those observations to explain possible symptoms, causes, environmental factors, prevention and next steps. No detection is treated as inconclusive rather than healthy.'),
 p('4. AI methodology','Section'),
 p('The supplied archive contains native best.pt and a compatible TorchScript export, training configuration, CSV metrics, confusion matrices and plotted examples. Model integration begins by auditing these artifacts and checking the loaded checkpoint against export metadata. New tests assess execution, coordinates and failure handling. They do not invent field accuracy or substitute a new model.'),
 p('Expected contribution','Section'),
 p('A focused, inspectable workflow may help farmers prepare better observations for expert consultation and give students a reproducible example of combining computer vision with generative AI. The expected contribution is accessible decision support, not autonomous diagnosis or guaranteed crop-loss reduction.'),
 PageBreak(),p('IMPLEMENTATION & EVALUATION PLAN','Kicker'),p('From model evidence to usable software','CoverTitle'),
 table([['Layer','Proposed implementation'],['User interface','React, TypeScript, Tailwind CSS; desktop and mobile layouts'],['API and inference','FastAPI, Ultralytics YOLO26n, Pillow, OpenCV; CPU execution'],['Generative guidance','Google Gemini API; backend-only key; English and Bengali'],['Persistence','Supabase PostgreSQL with RLS; SQLite for local operation'],['Delivery','Git/GitHub source; Vercel frontend; Hugging Face Docker Space']], [122,377]),
 p('5. Evaluation strategy','Section'),
 p('Three review rounds cover functionality, performance/security and submission readiness. Functional tests exercise the supplied weights, uploads, stored records, analytics and advisor context wiring. Security checks include session isolation, corrupt files, upload limits, rate limiting and CORS. Final review verifies documentation, screenshots, packaging and deployment prerequisites. External integrations are reported as unverified until valid owner credentials are configured.'),
 p('6. Feasibility and resource constraints','Section'),
 p('The design uses a single CPU model instance and avoids storing original photos. Free-tier deployment is a target within changing provider quotas, not an unlimited service guarantee. Hosted PostgreSQL preserves history across container restarts. Free-host cold starts, Gemini quotas and account setup are explicit operational constraints.'),
 p('7. Ethics, privacy and licensing','Section'),
 p('The UI communicates uncertainty and recommends expert confirmation. The advisor must not invent model observations or provide definitive chemical prescriptions. Secret keys remain on the backend. Original image retention is avoided. Ultralytics AGPL requirements and the training dataset\'s redistribution rights must be resolved before public publication; the supplied archive does not establish dataset permissions.'),
 p('8. Deliverables and expected outcomes','Section'),
 p('Deliverables comprise the full application and model, database schema, original evaluation evidence, documented checks, actual UI screenshots, a 1-2 page proposal, a 3-5 page final report, deployment guides and a ZIP package. Success means an operational local workflow with transparent limitations and a concrete path to credentialed public deployment.'),
 p('Primary basis: user-supplied trained-model archive and project requirements. Technical references: docs.ultralytics.com; ai.google.dev; fastapi.tiangolo.com; supabase.com/docs; huggingface.co/docs/hub/spaces-overview; vercel.com/docs. No agricultural impact experiment is claimed.','Note')]

inspection=json.loads((ROOT/'evaluation/model_inspection.json').read_text())
browser=json.loads((ROOT/'evaluation/browser_checks.json').read_text())
tests=ET.parse(ROOT/'evaluation/pytest-results.xml').getroot().find('testsuite')
test_count=tests.attrib['tests']; failures=int(tests.attrib['failures'])+int(tests.attrib['errors'])

report=[p('FINAL PROJECT REPORT','Kicker'),p('AgroVision AI','CoverTitle'),p(title,'Deck'),
 p('1. Introduction and problem definition','Section'),
 p('AgroVision AI is a focused agricultural screening application for lychee leaves. It addresses the gap between noticing a leaf symptom and obtaining useful, understandable next-step guidance. The implementation combines a supplied YOLO26n object detector with a generative advisor, while keeping model observations separate from uncertain explanations. It is intended for farmers, students and researchers, with explicit limits on diagnostic and field-performance claims.'),
 p('2. Implemented system architecture','Section'),
 table([['Component','Responsibility'],['React + Tailwind frontend','Upload, camera input, image preview, box overlay, private history, analytics and model-evidence pages'],['FastAPI service','Session validation, file checks, CPU inference, persistence, reports and advisor requests'],['YOLO26n singleton','Load supplied best.pt once; verify class IDs; return boxes and confidence'],['Gemini integration','Receive stored detections and question; return English/Bengali informational guidance'],['SQLite / PostgreSQL','Private session metadata, detections and advice; no original image storage']], [143,356]),
 p('Request flow','Section'),
 p('Browser image upload → validated API request → oriented image → YOLO26n inference → private stored record → scalable SVG box overlay. An advisor request refers to the saved record ID; the server checks ownership before sending its observations to Gemini. Analytics aggregate the same records rather than sample values.'),
 p('Delivery status','Section'),
 p('The application and real-model local workflow are implemented and tested. Public deployment, live Gemini output and hosted Supabase validation remain pending owner accounts and credentials. Deployment configuration and instructions are included. This report does not claim a public URL or completed external-service acceptance tests.'),
 PageBreak(),p('IMPLEMENTATION','Kicker'),p('A usable, private observation workflow','CoverTitle'),
 p('3. Frontend implementation','Section'),
 p('Six responsive views cover overview, detection, advisor, history, analytics and model performance. Upload supports drag-and-drop and camera file input. The user can inspect original and annotated views, adjust confidence, see object counts and inference timing, download JSON and print the current result to PDF. Clear loading, empty and error states distinguish service failures from inconclusive model output.'),
 picture(ROOT/'screenshots/02-detection-desktop.png',499,310),
 p('Figure 1. Actual running application, using the first tile of the supplied annotated validation montage. Red annotations belong to the original input; the gold box is new model output. This is a functional smoke test, not an independent field experiment.','Note'),
 p('4. Backend and persistence','Section'),
 p('FastAPI exposes health, classes, model information, prediction, advice, history, deletion, analytics and report endpoints. Pillow validates content and EXIF orientation; OpenCV converts RGB to the detector\'s BGR ndarray convention. A nonblocking inference lock bounds concurrency. JSON records preserve coordinates, confidence, dimensions, timestamp, threshold and an image hash. SQLite is verified locally. The supplied Supabase schema uses a dedicated role and transaction-local owner context for row-level security.'),
 p('Private sessions use 32-byte random bearer tokens, retained by the browser and hashed in the database. They expire after 30 days by default. Lost browser storage has no recovery mechanism; reports should be downloaded when needed. This is anonymous session access, not cross-device account authentication.'),
 PageBreak(),p('MODEL EVIDENCE','Kicker'),p('Measured results, carefully scoped','CoverTitle'),
 p('5. AI/ML methodology','Section'),
 p('The ZIP was inventoried and hashed; duplicate train directories and standalone best checkpoints were identified as identical copies. Export metadata and the loaded native checkpoint agree on all seven classes. The model has 2,506,530 parameters, uses a 640-pixel input size and was exported with Ultralytics 8.4.60. It was not retrained. Training configuration specifies 120 epochs; the CSV records 107 completed epochs.'),
 table([['Original validation metric','Value at epoch 87'],['Precision','0.96161'],['Recall','0.97663'],['mAP@50','0.99126'],['mAP@50-95','0.65741']], [285,214]),
 p('Epoch 87 has the highest recorded validation mAP50-95. The best.pt checkpoint\'s retained train_metrics match these values. A stripped checkpoint epoch of -1 is not treated as evidence of zero training. No new test-set accuracy is asserted.','Note'),
 picture(ROOT/'evaluation/confusion_matrix_normalized.png',390,245),
 p('Figure 2. Normalized confusion matrix supplied in the original training archive. Class labels are preserved. Other original curves and validation examples are included in evaluation/ and exposed by the model page.','Note'),
 p('6. Generative guidance','Section'),
 p('The advisor uses server-loaded observations, not user-supplied detection claims. It requests symptoms, possible causes, environmental risks, prevention and general management in the selected language. Prompts require uncertainty and expert confirmation and prohibit inventing detections or definitive pesticide prescriptions. Raw images are not sent to Gemini. The transport contract is tested, while response quality and bilingual correctness need live credentialed review.'),
 PageBreak(),p('TESTING & DISCUSSION','Kicker'),p('What was actually verified','CoverTitle'),
 p('7. Three review rounds','Section'),
 table([['Review','Executed evidence and outcome'],['1. Functional',f'{test_count} API checks; {failures} failures in final recorded run. Real weights exercised; SQLite history, ownership, reports and analytics verified. Two frontend unit checks and production build passed.'],['2. Performance / security',f'CPU median {inspection["median_warm_ms"]} ms across five warm runs; process RSS {inspection["process_rss_mb"]} MB. Corrupt inputs, limits, CORS, session isolation and rate limits tested. Frontend audit reported zero vulnerabilities after upgrade.'],['3. Submission',f'{len(browser["checks"])} browser checks passed, with no runtime errors. Desktop/mobile screenshots captured and inspected. Documentation, model provenance, deployment requirements and package contents reviewed.']], [116,383]),
 p('Reproduced issues and corrections','Section'),
 p('Initial tests exposed the detector library\'s optional decoder auto-install path for corrupt files. Upload decoding was isolated from that patch and automatic dependency installation disabled. A full 16-tile validation montage produced no default-threshold detections because each leaf was reduced substantially at inference size; a documented first-tile crop was used for a useful functional smoke test. The first test runner dependency tree had advisories; it was upgraded and audited again. Browser sandbox networking required local test servers outside the sandbox.'),
 p('Measurement limits','Section'),
 p('The timing sample is an annotated crop from existing validation evidence, not a random field photograph. Reported RSS is a process snapshot, not peak memory. Timing covers a local CPU workflow with two threads; it excludes network latency and is not a hosted-service SLA. A blank white image returned inconclusive, but this single check does not establish robust out-of-distribution detection.'),
 p('Unexecuted external checks','Section'),
 p('No live Gemini call, hosted PostgreSQL/RLS execution, public deployment, fresh Linux Docker build, physical phone-camera interaction or independent field-accuracy evaluation is claimed. The browser tests use mobile viewport emulation. The API test client emitted a dependency deprecation warning about its httpx transport; all final recorded assertions completed.'),
 p('8. Results and interpretation','Section'),
 p('The completed local workflow connects actual computer vision output to persistent records and user-facing decisions. The strong supplied mAP@50 and lower mAP50-95 show why a single headline accuracy would be misleading: stricter localization thresholds reduce the reported score. Field generalization, dataset split independence and agricultural advice quality remain research questions requiring new evidence.'),
 PageBreak(),p('DEPLOYMENT & FUTURE WORK','Kicker'),p('A reproducible path forward','CoverTitle'),
 p('9. Deployment design','Section'),
 p('The frontend is configured for Vercel, the FastAPI backend for a Hugging Face Docker Space on port 7860, and persistent records for Supabase PostgreSQL. CPU-only PyTorch and one worker target free hosting resources. Secrets are environment variables, CORS is restricted to the frontend origin, and the container runs as a non-root user. The detailed deployment guide includes account setup, database roles, environment configuration and end-to-end acceptance checks.'),
 p('Free-tier constraints','Section'),
 p('Provider documentation checked on 10 December 2026 describes Hugging Face CPU Basic with 2 vCPU, 16 GB memory and nonpersistent disk; Vercel Hobby is for personal/noncommercial use; Supabase Free has storage quotas and inactivity pauses. Gemini availability and quotas depend on model/account. Free operation is therefore a bounded deployment target, not a promise of indefinite zero-cost availability.'),
 p('10. Limitations and future improvements','Section'),
 p('The supplied archive lacks raw splits, dataset licensing, dataset-card information and independent field examples. Augmented-looking filenames are visible in validation montages, but leakage cannot be established or excluded without the original split records. Public redistribution needs provenance review. Session tokens can be lost or copied; a future production edition should use authenticated accounts and recovery. Larger histories need SQL-side aggregation and distributed limits. D-RISE was not implemented because an unvalidated visual heatmap would be misleading.'),
 p('Future research should collect consented, diverse lychee field images; audit split independence; report class-wise performance and calibration; test non-lychee rejection; measure hosted latency and peak memory; validate English/Bengali advice with agronomists; and evaluate faithful mask-based explanations before exposing them to users.'),
 p('11. Conclusion','Section'),
 p('AgroVision AI delivers a working local capstone application built around the user\'s real trained model. Its contribution is a traceable workflow from leaf image to spatial observation, private record and contextual advice request. The package makes the distinction between verified local behavior, original validation evidence and outstanding hosted/field evaluation explicit, supporting an honest academic submission and further development.'),
 p('References and primary evidence','Section'),
 p('[1] Supplied training archive; preserved CSV, args, export metadata and figures in evaluation/. [2] Ultralytics documentation and license: docs.ultralytics.com; ultralytics.com/license. [3] Gemini generateContent: ai.google.dev/api/generate-content. [4] Hugging Face Spaces: huggingface.co/docs/hub/spaces-overview. [5] Vercel Hobby: vercel.com/docs/plans/hobby. [6] Supabase documentation/pricing: supabase.com/docs; supabase.com/pricing. Full operational sources and limitations appear in the Markdown guides.','Note')]

assert build('Project_Proposal.pdf',proposal)==2
assert build('Final_Report.pdf',report)==5
