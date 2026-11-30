"""Documented Body Pose vocabulary and bounded analysis configuration."""
from dataclasses import dataclass, asdict
import math
from .contextual_contracts import number

VERSION = '1.0.0'
JOINTS = ('nose','neck','lEye','rEye','lEar','rEar','lShoulder','rShoulder',
          'lElbow','rElbow','lWrist','rWrist','lThumb','rThumb','lPinky','rPinky',
          'midHip','lHip','rHip','lKnee','rKnee','lAnkle','rAnkle','lHeel','rHeel',
          'lBigToe','rBigToe','lSmallToe','rSmallToe')
SKELETON = (('nose','neck'),('nose','lEye'),('nose','rEye'),('lEye','lEar'),('rEye','rEar'),
            ('neck','lShoulder'),('neck','rShoulder'),('neck','midHip'),
            ('lShoulder','lElbow'),('lElbow','lWrist'),('rShoulder','rElbow'),('rElbow','rWrist'),
            ('lWrist','lThumb'),('lWrist','lPinky'),('rWrist','rThumb'),('rWrist','rPinky'),
            ('midHip','lHip'),('midHip','rHip'),('lHip','lKnee'),('lKnee','lAnkle'),
            ('rHip','rKnee'),('rKnee','rAnkle'),('lAnkle','lHeel'),('lAnkle','lBigToe'),
            ('lBigToe','lSmallToe'),('rAnkle','rHeel'),('rAnkle','rBigToe'),('rBigToe','rSmallToe'))
SEGMENTS = {'shoulder_width':('lShoulder','rShoulder'),'hip_width':('lHip','rHip'),
            'torso':('neck','midHip'),'left_upper_arm':('lShoulder','lElbow'),
            'right_upper_arm':('rShoulder','rElbow'),'left_forearm':('lElbow','lWrist'),
            'right_forearm':('rElbow','rWrist'),'left_thigh':('lHip','lKnee'),
            'right_thigh':('rHip','rKnee'),'left_shin':('lKnee','lAnkle'),
            'right_shin':('rKnee','rAnkle')}
GROUPS = {'shoulders':('lShoulder','rShoulder'),'hips':('lHip','rHip'),
          'head':('nose','lEye','rEye','lEar','rEar')}


@dataclass(frozen=True)
class PoseConfig:
    bin_seconds: int = 5
    error_thresholds_cm: tuple[float, ...] = (10.0,20.0,40.0)
    segment_change_review_m: float = 0.2
    max_uncompressed_bytes: int = 8 * 1024**3
    max_line_bytes: int = 4 * 1024**2
    max_frames: int = 1_000_000
    max_players: int = 256
    max_players_per_frame: int = 64
    max_bins: int = 30_000
    max_examples: int = 5
    histogram_bins: int = 512
    histogram_relative_step: float = 0.05

    def __post_init__(self):
        if self.bin_seconds not in (1,5,10):
            raise ValueError('Bin size must be 1, 5 or 10 seconds')
        if not self.error_thresholds_cm or any(number(x) is None or x < 0 for x in self.error_thresholds_cm):
            raise ValueError('Error thresholds must be finite, nonnegative centimetres')
        if number(self.segment_change_review_m) is None or self.segment_change_review_m < 0:
            raise ValueError('Segment change review threshold must be finite and nonnegative')
        if not 0.01 <= self.histogram_relative_step <= 0.1 or not 64 <= self.histogram_bins <= 1024:
            raise ValueError('Unsupported bounded histogram configuration')
        for name,value in asdict(self).items():
            if name.startswith('max_') and (type(value) is not int or value <= 0):
                raise ValueError(f'{name} must be a positive integer')


def xyz(joint):
    if not isinstance(joint,dict):
        return None
    values=joint.get('xyz')
    if not isinstance(values,list) or len(values)!=3:
        return None
    coordinates=tuple(number(v) for v in values)
    return coordinates if all(v is not None for v in coordinates) else None


def distance(a,b):
    value=math.dist(a,b)
    return value if math.isfinite(value) else None
