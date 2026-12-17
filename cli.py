import argparse
import asyncio
from dolaai.agents.pr_review_agent import PRReviewAgent
from dolaai.agents.security_agent import SecurityAgent
from dolaai.agents.dependency_agent import DependencyAgent
from dolaai.agents.code_quality_agent import CodeQualityAgent
from dolaai.agents.report_agent import ReportAgent
from dolaai.core.models import ReviewContext
from dolaai.core.orchestrator import Orchestrator
from dolaai.github.client import GitHubClient
from dolaai.github.pull_requests import PullRequestService
from dolaai.reporting import ReportWriter
from dolaai.config import github_token

async def run(args):
    client = GitHubClient(github_token())
    try:
        service = PullRequestService(client)
        pr = await service.get(args.repo, args.pr)
        files = await service.files(args.repo, args.pr)
        context = ReviewContext(
            repository=args.repo, pull_number=args.pr, title=pr.get("title", ""),
            body=pr.get("body") or "", base_sha=pr["base"]["sha"],
            head_sha=pr["head"]["sha"], changed_files=files
        )
        orchestrator = Orchestrator([
            PRReviewAgent(), SecurityAgent(), DependencyAgent(), CodeQualityAgent()
        ])
        results = await orchestrator.review(context)
        report = ReportAgent().build(args.repo, args.pr, results)
        path = ReportWriter(args.report_dir).write(report)
        print(f"Report written: {path}")
        print(f"Findings: {report['summary']['findings']}; errors: {report['summary']['errors']}")
    finally:
        await client.close()

def main():
    parser = argparse.ArgumentParser(description="DolaAI PR review")
    parser.add_argument("--repo", required=True, help="OWNER/REPO")
    parser.add_argument("--pr", required=True, type=int)
    parser.add_argument("--report-dir", default="reports")
    args = parser.parse_args()
    asyncio.run(run(args))

if __name__ == "__main__":
    main()
