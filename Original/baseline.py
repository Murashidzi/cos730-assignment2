# COS730 Assignment 2 - Task 1: Baseline Implementation
# Student: Thomas Murashidzi
# Implements the baseline sequence diagram exactly as specified
# No optimisations introduced - per assignment Task 1 requirements

# =============================================================
# CLASS: NotificationService
# Participant 8 in baseline diagram
# =============================================================
class NotificationService:

    def notifyAcceptance(self):
        # Baseline Msg 21: notifyAcceptance() [alt: accepted]
        # Kung Ch 9 formal design notation - object to object call
        print("[NotificationService] Acceptance notification sent.")

    def notifyRejection(self):
        # Baseline Msg 22: notifyRejection() [alt: rejected]
        print("[NotificationService] Rejection notification sent.")

    def notifyRevision(self):
        # Baseline Msg 23: notifyRevision() [alt: revision]
        print("[NotificationService] Revision notification sent.")


# =============================================================
# CLASS: EvaluationManager
# Participant 7 in baseline diagram
# KNOWN VIOLATION: handles scoring, aggregation, consensus,
# rule application, and notification — violates High Cohesion
# and Pure Fabrication (Kung Ch 10 Sections 10.2, 10.16)
# =============================================================
class EvaluationManager:

    def __init__(self):
        self.scores = []
        self.notification_service = NotificationService()

    def startEvaluation(self):
        # Baseline Msg 15: startEvaluation()
        # Called by SubmissionController to begin evaluation phase
        print("[EvaluationManager] Evaluation started.")

    def submitScore(self, score):
        # Baseline Msg 16: submitScore(score) [loop: each reviewer]
        # Reviewer calls this once per reviewer in loop fragment
        print(f"[EvaluationManager] Score received: {score}")
        self.scores.append(score)

        # Baseline Msg 17: saveScore(score) - direct Database call
        # KNOWN VIOLATION: EvaluationManager directly couples
        # to Database (Kung Ch 10 Section 10.3 - Low Coupling)
        db = Database()
        db.saveScore(score)

    def calculateAverage(self):
        # Baseline Msg 18: calculateAverage() - self-message
        # Kung Figure 9.13 Case 4 - self-message notation
        # KNOWN VIOLATION: analytical responsibility belongs
        # in a dedicated Pure Fabrication (Kung Ch 10 Section 10.16)
        if not self.scores:
            return 0
        average = sum(self.scores) / len(self.scores)
        print(f"[EvaluationManager] Average calculated: {average}")
        return average

    def checkConsensus(self):
        # Baseline Msg 19: checkConsensus() - self-message
        # KNOWN VIOLATION: second distinct analytical responsibility
        # in same object - violates Pure Fabrication
        if not self.scores:
            return False
        consensus = max(self.scores) - min(self.scores) <= 2
        print(f"[EvaluationManager] Consensus reached: {consensus}")
        return consensus

    def applyRules(self, average):
        # Baseline Msg 20: applyRules() - self-message
        # KNOWN VIOLATION: decision logic scattered inside object
        # rather than centralised - violates Ch 15 rule-based design
        # KNOWN VIOLATION: third distinct responsibility - Pure Fabrication
        if average >= 7:
            outcome = "accepted"
        elif average >= 5:
            outcome = "revision"
        else:
            outcome = "rejected"
        print(f"[EvaluationManager] Rules applied. Outcome: {outcome}")
        return outcome

    def runEvaluation(self, reviewers):
        # Orchestrates the full evaluation sequence
        # Preserves baseline message order exactly
        for reviewer in reviewers:
            # Baseline Msg 16: loop [each reviewer]
            score = reviewer.submitScore()
            self.submitScore(score)

        # Baseline Msgs 18, 19, 20: self-messages in sequence
        average = self.calculateAverage()
        consensus = self.checkConsensus()
        outcome = self.applyRules(average)

        # Baseline Msgs 21, 22, 23: alt fragment [accepted/rejected/revision]
        if outcome == "accepted":
            self.notification_service.notifyAcceptance()
        elif outcome == "rejected":
            self.notification_service.notifyRejection()
        else:
            self.notification_service.notifyRevision()

        return outcome


# =============================================================
# CLASS: Reviewer
# Participant 6 in baseline diagram
# =============================================================
class Reviewer:

    def __init__(self, name, score, has_conflict=False, overloaded=False):
        self.name = name
        self.score = score
        self.has_conflict = has_conflict
        self.overloaded = overloaded

    def submitScore(self):
        # Baseline Msg 16: submitScore(score)
        # Reviewer submits score to EvaluationManager in loop
        print(f"[Reviewer:{self.name}] Submitting score: {self.score}")
        return self.score


# =============================================================
# CLASS: Database
# Participant 4 in baseline diagram
# KNOWN VIOLATION: called directly by SubmissionController
# and EvaluationManager - violates Low Coupling (Kung Ch 10
# Section 10.3) and Repository pattern (Kung Ch 17)
# =============================================================
class Database:

    def saveSubmission(self, data):
        # Baseline Msg 6: saveSubmission(data)
        print(f"[Database] Submission saved: {data}")
        return "confirmation"

    def fetchReviewers(self):
        # Baseline Msg 9: fetchReviewers()
        print("[Database] Fetching reviewers.")
        return [
            Reviewer("Dr_Smith", score=8),
            Reviewer("Dr_Jones", score=6, has_conflict=True),
            Reviewer("Dr_Nkosi", score=7),
            Reviewer("Dr_Patel", score=5, overloaded=True),
            Reviewer("Dr_Chen", score=9),
        ]

    def saveScore(self, score):
        # Baseline Msg 17: saveScore(score)
        print(f"[Database] Score saved: {score}")


# =============================================================
# CLASS: ReviewerManager
# Participant 5 in baseline diagram
# KNOWN VIOLATION: handles fetching, conflict filtering,
# and workload checking - violates High Cohesion
# (Kung Ch 10 Section 10.2)
# KNOWN VIOLATION: eager fetching before filtering -
# violates Expert pattern (Kung Ch 10 Section 10.6)
# =============================================================
class ReviewerManager:

    def __init__(self):
        self.db = Database()

    def getAvailableReviewers(self):
        # Baseline Msg 8: getAvailableReviewers()
        # Entry point called by SubmissionController

        # Baseline Msg 9: fetchReviewers() - fetches ALL before filtering
        # KNOWN VIOLATION: eager fetching (Kung Ch 10 Section 10.6)
        reviewer_list = self.db.fetchReviewers()

        # Baseline Msg 11: filterConflicts(reviewerList) - self-message
        # Kung Figure 9.13 Case 4
        filtered = self.filterConflicts(reviewer_list)

        # Baseline Msg 12: checkWorkload(reviewerList) - self-message
        filtered = self.checkWorkload(filtered)

        # Baseline Msg 13: filteredReviewers returned to SubmissionController
        return filtered

    def filterConflicts(self, reviewer_list):
        # Baseline Msg 11: filterConflicts(reviewerList) - self-message
        # KNOWN VIOLATION: conflict checking responsibility does not
        # belong here - violates High Cohesion (Kung Ch 10 Section 10.2)
        print("[ReviewerManager] Filtering conflicts.")
        return [r for r in reviewer_list if not r.has_conflict]

    def checkWorkload(self, reviewer_list):
        # Baseline Msg 12: checkWorkload(reviewerList) - self-message
        # KNOWN VIOLATION: workload checking is a third distinct
        # responsibility - violates High Cohesion (Kung Ch 10 Section 10.2)
        print("[ReviewerManager] Checking workload.")
        return [r for r in reviewer_list if not r.overloaded]


# =============================================================
# CLASS: Validator
# Participant 3 in baseline diagram
# =============================================================
class Validator:

    def validateFormat(self, data):
        # Baseline Msg 3: validateFormat(data)
        # Returns valid/invalid to SubmissionController
        is_valid = data is not None and len(str(data)) > 0
        result = "valid" if is_valid else "invalid"
        print(f"[Validator] Format check result: {result}")
        return result


# =============================================================
# CLASS: SubmissionController
# Participant 2 in baseline diagram
# KNOWN VIOLATION: calls Database directly (Kung Ch 10
# Section 10.3, Ch 17)
# KNOWN VIOLATION: controller sends notification via
# sendNotification() - bloated controller (Kung Ch 10
# Section 10.5.7)
# KNOWN VIOLATION: manages reviewer assignment loop directly
# =============================================================
class SubmissionController:

    def __init__(self):
        self.validator = Validator()
        self.db = Database()
        self.reviewer_manager = ReviewerManager()
        self.evaluation_manager = EvaluationManager()

    def submit(self, data):
        # Baseline Msg 2: submit(data) from UI

        # Baseline Msg 3: validateFormat(data)
        validation_result = self.validator.validateFormat(data)

        # Baseline Msg 4: valid/invalid returned
        # Baseline Msg 5: alt [invalid] - return error to UI
        if validation_result == "invalid":
            print("[SubmissionController] Validation failed. Returning error.")
            return self.returnError()

        # Baseline Msg 6: saveSubmission(data) - direct Database call
        # KNOWN VIOLATION: direct Database coupling (Kung Ch 10
        # Section 10.3, Ch 17)
        confirmation = self.db.saveSubmission(data)

        # Baseline Msg 7: confirmation received
        print(f"[SubmissionController] Confirmation: {confirmation}")

        # Baseline Msg 8: getAvailableReviewers()
        filtered_reviewers = self.reviewer_manager.getAvailableReviewers()

        # Baseline Msg 13: filteredReviewers received
        print(f"[SubmissionController] Filtered reviewers: "
              f"{[r.name for r in filtered_reviewers]}")

        # Baseline Msg 14: loop [assign reviewers] - assignReview()
        # KNOWN VIOLATION: per-reviewer loop - inefficient interaction
        # (Kung Ch 9 Section 9.3.7)
        for reviewer in filtered_reviewers:
            self.assignReview(reviewer)

        # Baseline Msg 15: startEvaluation()
        self.evaluation_manager.startEvaluation()
        outcome = self.evaluation_manager.runEvaluation(filtered_reviewers)

        # Baseline Msg 24: sendNotification()
        # KNOWN VIOLATION: controller handling notification
        # (Kung Ch 10 Section 10.5.7)
        self.sendNotification(outcome)

        return outcome

    def assignReview(self, reviewer):
        # Baseline Msg 14: assignReview() - called once per reviewer
        # in loop fragment [assign reviewers]
        print(f"[SubmissionController] Assigned reviewer: {reviewer.name}")

    def returnError(self):
        # Baseline Msg 5: return error [alt: invalid]
        return "error: invalid submission format"

    def sendNotification(self, outcome):
        # Baseline Msg 24: sendNotification()
        # KNOWN VIOLATION: notification responsibility on controller
        print(f"[SubmissionController] Sending notification for: {outcome}")


# =============================================================
# CLASS: UI
# Participant 1 in baseline diagram
# =============================================================
class UI:

    def __init__(self):
        self.controller = SubmissionController()

    def submitResearchOutput(self, data):
        # Baseline Msg 1: submitResearchOutput(data)
        # Researcher initiates interaction through UI
        print(f"[UI] Submitting research output: {data}")

        # Baseline Msg 2: submit(data) to SubmissionController
        result = self.controller.submit(data)

        print(f"[UI] Final result: {result}")
        return result


# =============================================================
# ENTRY POINT - run_baseline function for benchmarking
# =============================================================
def run_baseline(data):
    ui = UI()
    return ui.submitResearchOutput(data)


# Manual test
if __name__ == "__main__":
    print("=" * 60)
    print("BASELINE SYSTEM - Valid Submission")
    print("=" * 60)
    run_baseline("Research paper on eBPF security")

    print()
    print("=" * 60)
    print("BASELINE SYSTEM - Invalid Submission")
    print("=" * 60)
    run_baseline("")
