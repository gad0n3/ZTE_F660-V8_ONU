class WebGchDriver:
    """Handles high-level ONU management via Administrative Web .gch endpoints."""
    def __init__(self, session):
        self.session = session

    def get_all_stats(self):
        """Unified method to pull stats from multiple GCH endpoints."""
        # This will be expanded as we implement the WebSession with requests
        return self.session.get_gch_data("status_dev_info_t.gch")
