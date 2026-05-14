# COS730 Assignment 2 - Task 5: Optimised Implementation
# Student: Thomas Murashidzi
# Implements the optimised sequence diagram
# Fixes all 8 violations identified in Task 2

# =============================================================
# CLASS: NotificationService
# Participant 11 in optimised diagram
# FIX Violations 4 and 6: NotificationService called directly
# by DecisionEngine, not by SubmissionController
# Single responsibility: notification dispatch only
# =============================================================
class NotificationService:

    def notifyAcceptance(self, confirmation_id: str):
        # Optimised Msg 14a: notifyAcceptance(confirmationId:String):void
        # Called directly by DecisionEngine - fixes controller bloat
        # (Kung Ch 10 Section 10.5.7)
        print(f"[NotificationService] Acceptance notification sent "
              f"for submission: {confirmation_id}")

    def notifyRejection(self, confirmation_id: str):
        # Optimised Msg 14b: notifyRejection(confirmationId:String):void
        print(f"[NotificationService] Rejection notification sent "
              f"for submission: {confirmation_id}")

    def notifyRevision(self, confirmation_id: str):
        # Optimised Msg 14c: notifyRevision(confirmationId:String):void
        print(f"[NotificationService] Revision notification sent "
              f"for submission: {confirmation_id}")


# =============================================================
# CLASS: DecisionEngine
# Participant 10 in optimised diagram
# FIX Violation 3: Pure Fabrication - decision logic extracted
# from EvaluationManager into dedicated class (Kung Ch 10 S10.16)
# FIX Violation 7: Centralises scattered decision logic
# implementing Task 3 decision table (Kung Ch 15)
# Rules R5-R7 from decision table implemented here
# =============================================================
class DecisionEngine:

    def __init__(self):
        self.notification_service = NotificationService()

    def evaluate(self, result: dict) -> str:
        # Optimised Msg 13: decision := evaluate(result:AggregationResult):Decision
        # Implements Task 3 Decision Table Rules R4-R7
        average = result.get("average", 0)
        consensus = result.get("consensus", False)

        # Decision Table Rule R4: no consensus -> request additional review
        if not consensus:
            print("[DecisionEngine] No consensus reached. "
                  "Additional review required.")
            return "additional_review"

        # Decision Table Rule R5: consensus + average >= 7 -> accepted
        if average >= 7:
            decision = "accepted"
        # Decision Table Rule R6: consensus + 5 <= average < 7 -> rejected
        elif average >= 5:
            decision = "revision"
        # Decision Table Rule R7: consensus + average < 5 -> rejected
        else:
            decision = "rejected"

        print(f"[DecisionEngine] Decision reached: {decision}")
        return decision

    def notify(self, decision: str, confirmation_id: str):
        # Optimised Msgs 14a-14c: alt fragment [accepted/rejected/revision]
        # FIX Violation 6: DecisionEngine calls NotificationService directly
        # replaces three separate coupling points from EvaluationManager
        # (Kung Ch 10 Section 10.3)
        if decision == "accepted":
            self.notification_service.notifyAcceptance(confirmation_id)
        elif decision == "rejected":
            self.notification_service.notifyRejection(confirmation_id)
        elif decision == "revision":
            self.notification_service.notifyRevision(confirmation_id)


# =============================================================
# CLASS: ScoreAggregator
# Participant 9 in optimised diagram
# FIX Violation 3: Pure Fabrication - aggregation extracted
# from EvaluationManager self-calls (Kung Ch 10 Section 10.16)
# Single responsibility: score collection and aggregation only
# =============================================================
class ScoreAggregator:

    def __init__(self):
        self.scores = []

    def submitScore(self, reviewer_id: str, score: float):
        # Optimised Msg 11: submitScore(reviewerId:String, score:Score):void
        # Called by Reviewer in loop [for each reviewer in eligibleReviewers]
        print(f"[ScoreAggregator] Score received from "
              f"{reviewer_id}: {score}")
        self.scores.append(score)

    def aggregate(self, confirmation_id: str) -> dict:
        # Optimised Msg 12: aggregatedResult :=
        # aggregate(confirmationId:String):AggregationResult
        # FIX Violation 3: aggregation no longer a self-call on
        # EvaluationManager - dedicated Pure Fabrication object
        if not self.scores:
            return {"average": 0, "consensus": False}

        average = sum(self.scores) / len(self.scores)
        consensus = (max(self.scores) - min(self.scores)) <= 2

        print(f"[ScoreAggregator] Aggregation complete for "
              f"{confirmation_id}. Average: {average}, "
              f"Consensus: {consensus}")

        return {"average": average, "consensus": consensus}


# =============================================================
# CLASS: Reviewer
# Participant 8 in optimised diagram
# =============================================================
class Reviewer:

    def __init__(self, name: str, score: float,
                 has_conflict: bool = False,
                 overloaded: bool = False):
        self.name = name
        self.score = score
        self.has_conflict = has_conflict
        self.overloaded = overloaded

    def submitScore(self, aggregator: ScoreAggregator):
        # Optimised Msg 11: Reviewer submits score to ScoreAggregator
        # directly - not through EvaluationManager
        print(f"[Reviewer:{self.name}] Submitting score: {self.score}")
        aggregator.submitScore(self.name, self.score)


# =============================================================
# CLASS: ConflictWorkloadChecker
# Participant 7 in optimised diagram
# FIX Violation 1: Pure Fabrication - conflict and workload
# checking extracted from ReviewerManager (Kung Ch 10 S10.2)
# FIX Violation 8: Filtering applied before full fetch -
# fixes eager fetching (Kung Ch 10 Section 10.6)
# =============================================================
class ConflictWorkloadChecker:

    def filterEligible(self, candidates: list) -> list:
        # Optimised Msg 7: eligibleReviewers :=
        # filterEligible(candidates:List):List
        # Applies conflict and workload rules in single pass
        # FIX Violation 8: filtering applied immediately on
        # candidates list - no eager full fetch before filtering
        print("[ConflictWorkloadChecker] Filtering candidates.")
        eligible = [
            r for r in candidates
            if not r.has_conflict and not r.overloaded
        ]
        print(f"[ConflictWorkloadChecker] Eligible reviewers: "
              f"{[r.name for r in eligible]}")
        return eligible


# =============================================================
# CLASS: CandidateSelector
# Participant 6 in optimised diagram
# FIX Violation 1: High Cohesion - candidate identification
# extracted from ReviewerManager (Kung Ch 10 Section 10.2)
# Single responsibility: reviewer identification only
# =============================================================
class CandidateSelector:

    def __init__(self):
        self.conflict_workload_checker = ConflictWorkloadChecker()
        self._reviewer_pool = [
            Reviewer("Dr_Smith", score=8),
            Reviewer("Dr_Jones", score=6, has_conflict=True),
            Reviewer("Dr_Nkosi", score=7),
            Reviewer("Dr_Patel", score=5, overloaded=True),
            Reviewer("Dr_Chen", score=9),
        ]

    def getCandidates(self, confirmation_id: str) -> list:
        # Optimised Msg 6: candidates :=
        # getCandidates(confirmationId:String):List
        # FIX Violation 8: returns filtered candidates immediately
        # rather than full list - fixes eager fetching
        print(f"[CandidateSelector] Getting candidates for "
              f"{confirmation_id}.")

        # Optimised Msg 7: delegate filtering to ConflictWorkloadChecker
        eligible = self.conflict_workload_checker.filterEligible(
            self._reviewer_pool
        )

        # Optimised Msg 9: return eligibleReviewers to SubmissionController
        return eligible


# =============================================================
# CLASS: SubmissionRepository
# Participant 5 in optimised diagram
# FIX Violation 2: Repository pattern mediates all persistence
# Replaces direct Database access from SubmissionController
# and EvaluationManager (Kung Ch 10 Section 10.3, Ch 17)
# =============================================================
class SubmissionRepository:

    def saveSubmission(self, data: str) -> str:
        # Optimised Msg 5: confirmationId :=
        # saveSubmission(data:String):String
        # FIX Violation 2: Repository mediates persistence -
        # SubmissionController no longer calls Database directly
        confirmation_id = f"CONF_{abs(hash(data)) % 100000}"
        print(f"[SubmissionRepository] Submission saved. "
              f"ID: {confirmation_id}")
        return confirmation_id


# =============================================================
# CLASS: Validator
# Participant 4 in optimised diagram
# Unchanged from baseline - already correctly designed
# =============================================================
class Validator:

    def validateFormat(self, data: str) -> bool:
        # Optimised Msg 3: isValid :=
        # validateFormat(data:String):boolean
        # Returns boolean directly - cleaner than baseline string return
        is_valid = data is not None and len(str(data)) > 0
        print(f"[Validator] Format check result: "
              f"{'valid' if is_valid else 'invalid'}")
        return is_valid


# =============================================================
# CLASS: SubmissionController
# Participant 3 in optimised diagram
# FIX Violation 2: No longer calls Database directly
# FIX Violation 4: No longer calls sendNotification()
# FIX Violation 5: Single batch assignReviewers() call
# Clean coordinator - delegates all logic to expert objects
# =============================================================
class SubmissionController:

    def __init__(self):
        self.validator = Validator()
        self.submission_repo = SubmissionRepository()
        self.candidate_selector = CandidateSelector()
        self.score_aggregator = ScoreAggregator()
        self.decision_engine = DecisionEngine()

    def submit(self, data: str) -> str:
        # Optimised Msg 2: result := submit(data:String):String

        # Optimised Msg 3: validateFormat
        is_valid = self.validator.validateFormat(data)

        # Optimised Msg 4: alt [isValid = false]
        if not is_valid:
            print("[SubmissionController] Validation failed. "
                  "Returning error.")
            return self.returnError()

        # Optimised Msg 5: saveSubmission via Repository
        # FIX Violation 2: delegates to SubmissionRepository
        # not Database directly
        confirmation_id = self.submission_repo.saveSubmission(data)

        # Optimised Msg 6: getCandidates
        eligible_reviewers = self.candidate_selector.getCandidates(
            confirmation_id
        )

        # Optimised Msg 10: assignReviewers - single batch call
        # FIX Violation 5: one call replaces N per-reviewer calls
        # (Kung Ch 9 Section 9.3.7)
        self.assignReviewers(eligible_reviewers,
                             self.score_aggregator)

        # Optimised Msg 12: aggregate all scores
        aggregated_result = self.score_aggregator.aggregate(
            confirmation_id
        )

        # Optimised Msg 13: evaluate via DecisionEngine
        # FIX Violation 7: decision logic centralised in
        # DecisionEngine implementing Task 3 decision table
        decision = self.decision_engine.evaluate(aggregated_result)

        # Optimised Msgs 14a-14c: DecisionEngine handles notification
        # FIX Violation 4: controller no longer sends notification
        self.decision_engine.notify(decision, confirmation_id)

        # Optimised Msg 16: return status to UI
        status = self.submissionComplete(decision)
        return status

    def assignReviewers(self, reviewers: list,
                        aggregator: ScoreAggregator):
        # Optimised Msg 10: assignReviewers(eligibleReviewers:List):void
        # FIX Violation 5: single method call - batch assignment
        # replaces per-reviewer loop from baseline
        print(f"[SubmissionController] Assigning "
              f"{len(reviewers)} reviewers.")

        # Optimised Msg 11: loop [for each reviewer]
        # Reviewer submits score directly to ScoreAggregator
        for reviewer in reviewers:
            reviewer.submitScore(aggregator)

    def returnError(self) -> str:
        # Optimised Msg 4a: returnError():void [alt: isValid = false]
        return "error: invalid submission format"

    def submissionComplete(self, decision: str) -> str:
        # Optimised Msg 16: status :=
        # submissionComplete(decision:Decision):String
        print(f"[SubmissionController] Submission complete. "
              f"Decision: {decision}")
        return decision


# =============================================================
# CLASS: UI
# Participant 2 in optimised diagram
# Unchanged structure - boundary object only
# =============================================================
class UI:

    def __init__(self):
        self.controller = SubmissionController()

    def submitResearchOutput(self, data: str) -> str:
        # Optimised Msg 1: <<submitResearchOutput(data)>>
        print(f"[UI] Submitting research output: {data}")

        # Optimised Msg 2: submit(data) to SubmissionController
        result = self.controller.submit(data)

        # Optimised Msg 17: <<display outcome>>
        print(f"[UI] Final result: {result}")
        return result


# =============================================================
# ENTRY POINT - run_optimised function for benchmarking
# =============================================================
def run_optimised(data: str) -> str:
    ui = UI()
    return ui.submitResearchOutput(data)


# Manual test
if __name__ == "__main__":
    print("=" * 60)
    print("OPTIMISED SYSTEM - Valid Submission")
    print("=" * 60)
    run_optimised("Research paper on eBPF security")

    print()
    print("=" * 60)
    print("OPTIMISED SYSTEM - Invalid Submission")
    print("=" * 60)
    run_optimised("")
