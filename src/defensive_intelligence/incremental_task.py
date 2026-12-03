"""Single-task checkpoint contract. No multi-match scheduler or experiment runner."""
from dataclasses import asdict, dataclass
from pathlib import Path
import json
from typing import TypedDict
from .episode_runtime import digest
from .catalog import write_json_atomic
from .artifact_contracts import ArtifactReference


@dataclass(frozen=True)
class TaskIdentity:
    match_id: str
    episode: dict
    scientific_configuration: dict
    sources: dict
    implementation: dict
    version: str='1.0.0'

    @property
    def key(self): return digest(asdict(self))


class RunRecord(TypedDict):
    task: dict
    task_id: str
    state: str
    completed: dict[str,dict]
    errors: list[dict[str,str]]
    cancellation_requested: bool
    operational_budget: dict[str,float|int]


class Checkpoint:
    def __init__(self, root, task, *, checkpoint_root=None, budget_seconds=180, budget_bytes=1536*1024**2):
        if budget_seconds<=0 or budget_bytes<=0: raise ValueError('Positive operational budgets required')
        self.root=Path(root); self.task=task
        self.path=Path(checkpoint_root or self.root)/'derived'/'task-checkpoints'/task.key/'run.json'
        self.data: RunRecord=dict(task=asdict(task),task_id=task.key,state='PENDING',completed={},errors=[],
            cancellation_requested=False,operational_budget=dict(seconds=budget_seconds,bytes=budget_bytes))
        if self.path.exists():
            self.data=json.loads(self.path.read_text(encoding='utf-8'))
            if self.data['task']!=asdict(task) or self.data['task_id']!=task.key: raise ValueError('Incompatible checkpoint')
            self.validate()

    def save(self):
        self.path.parent.mkdir(parents=True,exist_ok=True); write_json_atomic(self.path,self.data)

    def validate(self):
        for ref in self.data['completed'].values(): ArtifactReference(**ref).resolve(self.root)

    def start(self):
        self.validate()
        if self.data['state']=='COMPLETE': return False
        self.data.update(state='RUNNING',cancellation_requested=False); self.save(); return True

    def cancel(self):
        self.data['cancellation_requested']=True; self.save()

    def commit_step(self, name, artifact):
        # Re-read cancellation at the step boundary; no interruption of an engine.
        if self.path.exists() and json.loads(self.path.read_text(encoding='utf-8')).get('cancellation_requested'):
            self.data.update(state='CANCELLED',cancellation_requested=True); self.save(); return False
        if self.data['state']!='RUNNING': raise ValueError('Task is not running')
        artifact.resolve(self.root); self.data['completed'][name]=artifact.plain(); self.save(); return True

    def fail(self, stage, message):
        self.data['errors'].append(dict(stage=stage,message=message)); self.data['state']='FAILED'; self.save()

    def complete(self, required_steps):
        self.validate()
        if self.path.exists() and json.loads(self.path.read_text(encoding='utf-8')).get('cancellation_requested'):
            self.data['cancellation_requested']=True
        if self.data['cancellation_requested']: self.data['state']='CANCELLED'
        elif not set(required_steps)<=set(self.data['completed']): raise ValueError('Required checkpoint steps missing')
        else: self.data['state']='COMPLETE'
        self.save()
