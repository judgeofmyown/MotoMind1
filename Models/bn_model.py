from pgmpy.models import DiscreteBayesianNetwork
from pgmpy.estimators import BayesianEstimator
from config import EDGE_LIST, BN_COLUMNS
from pgmpy.inference import VariableElimination

def build_bn_model() -> DiscreteBayesianNetwork:
    bn = DiscreteBayesianNetwork()
    bn.add_nodes_from(BN_COLUMNS)
    bn.add_edges_from(EDGE_LIST)
    return bn

def train_bn_model(bn, df):
    bn.fit(df[BN_COLUMNS], estimator=BayesianEstimator, prior_type="BDeu", equivalent_sample_size=20)
    return bn

def infer_bn(bn_model, evidence: dict, query_vars: list):
    infer = VariableElimination(bn_model)
    results = {}
    for var in query_vars:
        q = infer.query(variables=[var], evidence=evidence)
        factor = q[var] if isinstance(q, dict) else q
        results[var] = dict(zip(factor.state_names[var], factor.values.flatten()))
    return results