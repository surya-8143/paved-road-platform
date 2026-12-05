# What happened when I made a Lambda deployment prove it was safe

A pull request added a NAT gateway to my cloud project. OpenTofu produced a plan. The next step rejected it and named the resource. The distinction matters on a student account. A provider can accept a perfectly valid resource that I never intended to operate or pay for. I left that pull request open so another developer can read the three-line change, look at the failure and decide whether the rule does what it promises. [NAT gateway PR](https://github.com/surya-8143/paved-road-platform/pull/1)

I built a small service to keep the application behavior easy to verify. It greets a caller, reports liveness and increments a counter. On AWS, a Function URL accepts signed requests and DynamoDB stores the counter. The local Kubernetes version uses memory. Two consecutive successful writes are a more useful demonstration than a screenshot of a green deployment. On AWS I also read the table with strong consistency to check that the second response agreed with storage. [AWS smoke result](evidence/aws-demo-smoke-2026-11-29.json)

## Follow one release

The service repository calls a workflow in the platform repository at a specific Git commit. The template calls the same workflow. That gives me one place to fix packaging or signing for future services. It also means a platform change needs an explicit revision update before consumers inherit it. The generated demo repository proves that the workflow can build a consumer outside its own repository.

Initially, one scan appeared to find very little. It had failed to inventory installed packages inside the Lambda build. Counting findings alone would have rewarded that mistake. The release gate now requires a populated software inventory. A subsequent image build did contain real high-severity findings, and the jobs that publish the release were skipped. Fixing the build and keeping the scanner strict gave me a much better acceptance test than an assertion that software had been scanned. [Build history](SUPPLY_CHAIN_EVIDENCE.md)

The output includes a Lambda ZIP and native AMD64 and ARM64 container images. The publisher receives the image bytes that passed the gate. Signatures and software bills of materials are checked per architecture, and a signed manifest records the Lambda hash. That distinction changes what I review during deployment. I can compare the approved hash with the deployed package and investigate a disagreement without trying to rebuild a previous release from memory. [Downloadable operations release](https://github.com/surya-8143/paved-road-demo-service/releases/tag/v0.2.0-operations)

## Two failures changed the implementation

A database policy worked on an offline creation plan and then rejected a legitimate refresh in AWS. The provider represented the default AWS-owned encryption configuration differently after creation. I kept the raw plan and narrowed the rule to accept that exact representation. Unknown values and alternative configurations still go through their own checks. Without the live refresh, the project could have passed its tests while being unable to repair a deployed service. [Refresh finding](evidence/aws-refresh-policy-finding-2026-11-26.json)

In the local cluster, I tried scaling the admission controller down to zero. Its graceful shutdown removed webhooks. That exposed a gap in a design that otherwise rejected unsafe pods. A native Kubernetes admission guard now prevents this operator action. A separate outage drill checks how admission behaves when its backend genuinely becomes unavailable. Both cases matter because a graceful shutdown and an outage can leave different resources in the API server. [Recovery drills](evidence/recovery-recreated-2026-11-20.json)

## What I measured

Six hosted pull requests exercised infrastructure rules. They covered a NAT gateway, missing ownership tags, excess DynamoDB read capacity, Lambda memory, public access and long log retention. Some plans violated more than one rule. The table links the actual jobs and says which checks failed. I can point a reviewer to one specific rejection instead of asking them to infer protection from the number of policy files. [Gate evidence](GATE_EVIDENCE.md)

I timed three runs from a fresh service directory to working local HTTP requests. They took 107.950, 7.558 and 7.130 seconds. Docker could reuse its layers, so the median of 7.558 seconds describes this workstation with its existing cache. The generated repository's first successful hosted pipeline took 221 seconds. Neither clock includes a new cloud repository registration, IAM review and successful cloud smoke. I'd measure that whole interval before quoting a time-to-cloud claim. [Onboarding measurements](evidence/local-onboarding-2026-12-04.json)

The AWS trial also taught me to distinguish events that sound similar in a project presentation. The first throttle alarm had no email destination. Later, AWS confirmed the subscription. On December 5, I triggered four throttles against the deployed function. CloudWatch recorded that it entered ALARM and published to SNS. The recipient confirmed the alarm email reached the inbox. A scheduled audit also caught the concurrency change and opened a GitHub issue. I closed it after repair and a clean audit. [Alarm, receipt and recovery evidence](evidence/aws-operations-2026-12-05.json)

## The constraint I kept

The personal Free Plan account restricts IAM identity providers. I kept the account on that plan. GitHub builds and signs artifacts, and a local operator with temporary credentials reviews and applies an exact saved plan. The operator has broad account permissions. A scoped runtime role protects the running application. Those two identities have different responsibilities and different trust assumptions. A compatible account would let me run the missing federated role-assumption and protected deployment tests.

I would spend additional infrastructure budget on a genuinely independent deployment environment and a longer measurement window. Three requests from a local smoke test were enough to check that the logging and SLO calculation worked. They could never establish 30 days of availability. The last AWS teardown removed six workload resources, while the private state and bootstrap are retained for reproduction. Those are the results I can defend in an interview. [Acceptance record](PROJECT_STATUS.md) · [Five-minute demo](demo/paved-road-demo.mp4)
