"""View-scoped persistent widget values, separate from Streamlit widget lifetime."""
import hashlib
import json
import streamlit as _st

RESULT_KEYS = ('profile','quality','tracking_quality','contextual_quality','pose_quality')


def remember_results(mid):
    saved = _st.session_state.setdefault('_results_by_match',{})
    for key in RESULT_KEYS:
        value = _st.session_state.get(key)
        if value: saved.setdefault(value[0],{})[key] = value
    for key,value in saved.get(mid,{}).items():
        _st.session_state[key] = value


class PersistentStreamlit:
    """Only widgets are wrapped; analytic functions and rendering remain unchanged."""
    def __getattr__(self, name):
        function = getattr(_st,name)
        if name not in ('selectbox','multiselect','slider','number_input','checkbox','text_input'):
            return function
        def widget(label,*args,**kwargs):
            scope = _st.session_state.get('_active_view','common')
            if label=='Dataset to inspect': scope='dataset'
            identity = (scope,_st.session_state.get('selected_match_id'),label,kwargs.get('key'),
                        args[0] if name in ('selectbox','multiselect') and args else kwargs.get('options'),
                        kwargs.get('min_value'),kwargs.get('max_value'))
            key = '_view_'+hashlib.sha256(json.dumps(identity,default=str,sort_keys=True).encode()).hexdigest()[:24]
            values = _st.session_state.setdefault('_view_values',{})
            if key not in _st.session_state and key in values:
                restored=values[key]
                if name=='selectbox':
                    options=list(args[0] if args else kwargs['options'])
                    kwargs['index']=options.index(restored) if restored in options else None
                elif name=='multiselect':
                    kwargs['default']=restored
                elif name=='text_input' and args:
                    args=(restored,*args[1:])
                else:
                    kwargs['value']=restored
            kwargs['key']=key
            value = function(label,*args,**kwargs)
            values[key]=value
            return value
        return widget


persistent_streamlit = PersistentStreamlit()
