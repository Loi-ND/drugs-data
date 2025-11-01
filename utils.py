import requests
from parsel import Selector
from typing import List
from pprint import pprint

def traverse(node, results: List[str]):
    # node.getchildren() không tồn tại trong parsel,
    # ta lấy child nodes qua xpath('*')
    children = node.xpath("./*")

    if not children:  # nếu không có con => leaf node
        text = node.xpath("normalize-space(text())").get()
        if text:
            results.append(text)
    else:
        for child in children:
            traverse(child, results)
        # Lấy tail text (text nằm sau thẻ con)
        tail_texts = node.xpath("normalize-space(text())").getall()
        for t in tail_texts:
            if t.strip():
                results.append(t.strip())
    return results

def extract_drug_info(url: str) -> List[str]:
    results = []
    try:
        response = requests.get(url)
        response.raise_for_status()
        html_text = response.text
        tree = Selector(text=html_text)
        describe = tree.xpath("//*[@id='__next']/div[1]/div[2]/div[3]/div/div/div[1]/div[2]/div")
        details = tree.xpath("//*[@id='content-wrapper']/div[1]/div[2]")
        traverse(node=describe, results=results)
        traverse(node=details, results=results)

    except Exception as e:
        print(f"Error extracting drug info: {e}")
    
    return results

def crawl_drug_info(url: str, dest_dir: str):
    results = extract_drug_info(url=url)
    results = results[:3] + results[9:]
    slug = url.rstrip("/").split("/")[-1].replace(".html","")
    filename = slug + ".txt"
    with open(f"./data/details/{dest_dir}/{filename}", mode='w', encoding='utf-8') as file:
        file.writelines("\n".join(results))