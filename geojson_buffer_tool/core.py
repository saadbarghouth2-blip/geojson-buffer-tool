# SPDX-License-Identifier: MIT
# Copyright (c) 2026 Open Tool contributors
import copy,math
from shapely.geometry import shape,mapping
from shapely.ops import transform
from pyproj import CRS,Transformer
from .io import features,collection

def buffer_features(document,distance,working_crs,source_crs='EPSG:4326'):
    distance=float(distance)
    if not math.isfinite(distance):raise ValueError('Buffer distance must be finite.')
    try:
        projected=CRS.from_user_input(working_crs)
        if not projected.is_projected:raise ValueError('The working CRS must be projected.')
        units=[axis.unit_conversion_factor for axis in projected.axis_info[:2]]
        if len(units)!=2 or any(abs(v-1)>1e-12 for v in units):raise ValueError('Select a projected working CRS whose horizontal axes use metres.')
        forward=Transformer.from_crs(source_crs,projected,always_xy=True).transform;backward=Transformer.from_crs(projected,source_crs,always_xy=True).transform
    except ValueError:raise
    except Exception as exc:raise ValueError('Invalid source or working CRS.') from exc
    output=[]
    for feature in features(document):
        item=copy.deepcopy(feature);item.pop('bbox',None)
        if item.get('geometry') is not None:
            geometry=shape(item['geometry'])
            if not geometry.is_valid:raise ValueError('Input geometry must be valid.')
            value=transform(backward,transform(forward,geometry).buffer(distance));item['geometry']=mapping(value) if not value.is_empty else None
        output.append(item)
    return collection(output,document)
