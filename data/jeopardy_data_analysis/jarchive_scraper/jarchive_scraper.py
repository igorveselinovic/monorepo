#!/usr/bin/env python3
"""Scrape the games and clue data listed for Jeopardy! season 42."""

import json
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup


SEASON_URL = "https://j-archive.com/showseason.php?season=42"
OUTPUT_FILE = Path("jeopardy_season_42.json")
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; JeopardySeasonScraper/1.0)"}


def text(element):
	return element.get_text(" ", strip=True) if element else ""


def scrape_game(session, url):
	response = session.get(url, timeout=30)
	response.raise_for_status()
	soup = BeautifulSoup(response.text, "html.parser")
	game = {"url": url, "title": text(soup.title), "rounds": []}

	for table in soup.select("table.round"):
		round_id = table.get("id", "")
		round_name = {
			"jeopardy_round": "Jeopardy!",
			"double_jeopardy_round": "Double Jeopardy!",
			"final_jeopardy_round": "Final Jeopardy!",
		}.get(round_id, round_id)
		categories = [text(cell) for cell in table.select("td.category_name")]
		clues = []

		for cell in table.select("td.clue"):
			clue_node = cell.select_one(".clue_text")
			if not clue_node:
				continue

			answer = ""
			# J-Archive reveals responses in a sibling element on hover.
			response_node = clue_node.find_next_sibling()
			if response_node:
				answer = text(response_node)
			if not answer:
				raw = " ".join(clue_node.get("onmouseover", [])) if isinstance(clue_node.get("onmouseover"), list) else clue_node.get("onmouseover", "")
				match = re.search(r"response\s*:\s*'((?:\\.|[^'])*)'", raw, re.I)
				if match:
					answer = match.group(1).replace("\\'", "'").replace("\\\"", '"')

			clues.append({
				"id": cell.get("id", ""),
				"category": categories[0] if categories else "",
				"value": text(cell.select_one(".clue_value")),
				"clue": text(clue_node),
				"answer": answer,
			})

		if clues:
			game["rounds"].append({"name": round_name, "categories": categories, "clues": clues})

	return game


def main():
	with requests.Session() as session:
		session.headers.update(HEADERS)
		response = session.get(SEASON_URL, timeout=30)
		response.raise_for_status()
		soup = BeautifulSoup(response.text, "html.parser")

		game_urls = list(dict.fromkeys(
			urljoin(SEASON_URL, link["href"])
			for link in soup.select('a[href*="showgame.php?game_id="]')
		))
		if not game_urls:
			raise RuntimeError("No game links found on the season 42 page")

		games = []
		for index, url in enumerate(game_urls, start=1):
			print(f"Scraping game {index}/{len(game_urls)}")
			try:
				games.append(scrape_game(session, url))
			except requests.RequestException as error:
				print(f"Could not scrape {url}: {error}")
			if index < len(game_urls):
				time.sleep(1)  # Keep requests to the archive polite.

	OUTPUT_FILE.write_text(json.dumps(games, ensure_ascii=False, indent=2), encoding="utf-8")
	print(f"Saved {len(games)} games to {OUTPUT_FILE.resolve()}")


if __name__ == "__main__":
	main()
