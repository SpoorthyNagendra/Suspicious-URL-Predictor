import networkx as nx


def build_campaign_graph(data):

    G = nx.Graph()

    for item in data:

        domain = item["domain"]
        title_hash = item["title_hash"]
        cert_fp = item["cert_fingerprint"]

        G.add_node(domain)

        if title_hash:
            G.add_edge(domain, title_hash)

        if cert_fp:
            G.add_edge(domain, cert_fp)

    return G


def get_campaign_clusters(graph):

    clusters = list(nx.connected_components(graph))

    return clusters