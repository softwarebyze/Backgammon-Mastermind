"""Train the bundled local crop classifier; no network or data downloads.

Create crops first with make-patches.ts. Requires torch and numpy in a development
venv, not in the app. Seeds and CPU thread count are pinned for repeatability.
"""
import json
import sys
from pathlib import Path
import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/board-checker-training')
torch.manual_seed(38171)
np.random.seed(38171)
torch.set_num_threads(4)

class CheckerNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.conv1 = nn.Conv2d(1, 6, 3, stride=2)
        self.conv2 = nn.Conv2d(6, 12, 3, stride=2)
        self.dense1 = nn.Linear(300, 16)
        self.dense2 = nn.Linear(16, 1)

    def forward(self, x):
        x = torch.relu(self.conv1(x))
        x = torch.relu(self.conv2(x))
        x = torch.relu(self.dense1(x.flatten(1)))
        return self.dense2(x).flatten()

def load(split):
    x = torch.from_numpy(np.fromfile(DATA / f'{split}.f32', dtype='<f4').reshape(-1, 1, 24, 24))
    y = torch.from_numpy(np.fromfile(DATA / f'{split}.labels', dtype=np.uint8).astype(np.float32))
    return x, y

train_x, train_y = load('train')
valid_x, valid_y = load('validation')
model = CheckerNet()
optimizer = torch.optim.AdamW(model.parameters(), lr=0.0015, weight_decay=0.001)
loss_fn = nn.BCEWithLogitsLoss()
best_loss = float('inf')
best_state = None
for epoch in range(24):
    model.train()
    order = torch.randperm(len(train_x))
    losses = []
    for indexes in order.split(128):
        x = train_x[indexes].clone()
        # Geometry must survive checker/board contrast inversion and camera noise.
        signs = torch.where(torch.rand(len(x), 1, 1, 1) > 0.5, 1., -1.)
        x = (x * signs + torch.randn_like(x) * 0.035).clamp(-3, 3)
        optimizer.zero_grad()
        loss = loss_fn(model(x), train_y[indexes])
        loss.backward()
        optimizer.step()
        losses.append(loss.item())
    model.eval()
    with torch.no_grad():
        logits = torch.cat([model(x) for x in valid_x.split(512)])
        val_loss = loss_fn(logits, valid_y).item()
        accuracy = ((logits > 0) == (valid_y > 0)).float().mean().item()
    if val_loss < best_loss:
        best_loss = val_loss
        best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
    print(f'epoch {epoch+1}: loss={np.mean(losses):.5f} validation={val_loss:.5f} accuracy={accuracy:.5f}', flush=True)

model.load_state_dict(best_state)
model.eval()
layers = []
for layer in [model.conv1, model.conv2, model.dense1, model.dense2]:
    conv = isinstance(layer, nn.Conv2d)
    layers.append({
        'weight': [round(float(v), 8) for v in layer.weight.detach().flatten()],
        'bias': [round(float(v), 8) for v in layer.bias.detach().flatten()],
        'input': layer.in_channels if conv else layer.in_features,
        'output': layer.out_channels if conv else layer.out_features,
        'kernel': 3 if conv else 1,
        'stride': 2 if conv else 1,
    })
report = {'seed':38171, 'trainCrops':len(train_y), 'validationCrops':len(valid_y), 'selectedValidationLoss':best_loss, 'threshold':0.5}
for split in ['validation', 'test']:
    x, y = load(split)
    with torch.no_grad():
        scores = torch.cat([model(batch).sigmoid() for batch in x.split(512)])
    pred = scores >= 0.5
    truth = y > 0
    report[split] = {'crops':len(y), 'accuracy':float((pred == truth).float().mean()), 'falsePositiveRate':float(pred[~truth].float().mean()), 'recall':float(pred[truth].float().mean())}
    if split == 'test':
        indexes = list(range(0, min(64, len(y))))
        parity = [{'patch':x[i].flatten().tolist(), 'probability':float(scores[i])} for i in indexes]
        (DATA / 'parity.json').write_text(json.dumps(parity))
output = ROOT / 'assets/board-vision/checker-model.json'
output.write_text(json.dumps({'version':1, 'size':24, 'cropRadius':1.4, 'description':'Synthetic-only checker crop classifier; score is not calibrated real-photo confidence.', 'training':report, 'layers':layers}, separators=(',', ':'))+'\n')
(DATA / 'training-report.json').write_text(json.dumps(report, indent=2)+'\n')
print(json.dumps(report, indent=2))
print('Weights:', output, output.stat().st_size, 'bytes')
